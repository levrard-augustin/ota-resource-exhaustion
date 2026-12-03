#!/usr/bin/env python3
import subprocess
import time
import signal
import sys

commande = [
    "sudo", "swupdate",
    "-v",
    "-H", "rpi:1.0",
    "-k", "/home/admin/swupdate-cert.pem",
    "-b", "none",
    "-u", "-t default -u http://10.0.0.93:8080 -i rpi-01 -p 2"
]

processus = None

def arreter(signum, frame):
    global processus
    print("\nArrêt du script...", flush=True, file=sys.stderr)
    if processus and processus.poll() is None:
        processus.terminate()
        try:
            processus.wait(timeout=2)
        except subprocess.TimeoutExpired:
            processus.kill()
            processus.wait()
    sys.exit(0)

signal.signal(signal.SIGINT, arreter)
signal.signal(signal.SIGTERM, arreter)

try:
    print("[*] Lancement du daemon SWUpdate avec watchdog anti-blocage...", flush=True)
    
    while True:
        processus = subprocess.Popen(commande)
        
        start_time = time.time()
        while processus.poll() is None:
            time.sleep(1)
            if time.time() - start_time > 4.15:
                print("\n[!] SWUpdate semble figé (annulation/attente). Relance forcée...", flush=True)
                processus.terminate()
                try:
                    processus.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    processus.kill()
                    processus.wait()
                break
        

except KeyboardInterrupt:
    arreter(signal.SIGINT, None)
