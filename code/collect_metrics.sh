#!/bin/bash
INTERFACE="eth0"
FICHIER_SORTIE="mesures_completes.csv"

echo "Temps(s);CPU_Pourcent;Temperature_C;RAM_Utilisee_Mo;Reseau_Rx_Octets_par_s" > $FICHIER_SORTIE

echo "Début de la collecte des métriques sur $INTERFACE..."
echo "Enregistrement dans $FICHIER_SORTIE (Appuyez sur Ctrl+C pour arrêter)"

temps=1

while true; do
    rx_avant=$(cat /sys/class/net/$INTERFACE/statistics/rx_bytes 2>/dev/null || echo 0)
    temp=$(vcgencmd measure_temp | sed "s/temp=//;s/'C//")
    ram=$(free -m | awk '/Mem:/ {print $3}')
    sleep 1
    rx_apres=$(cat /sys/class/net/$INTERFACE/statistics/rx_bytes 2>/dev/null || echo 0)
    rx_octets_s=$((rx_apres - rx_avant))
    cpu_idle=$(vmstat 1 2 | tail -1 | awk '{print $15}')
    cpu=$((100 - cpu_idle))
    echo "T=$temps s | CPU: $cpu% | Temp: $temp°C | RAM: $ram Mo | Net: $rx_octets_s o/s"
    echo "$temps;$cpu;$temp;$ram;$rx_octets_s" >> $FICHIER_SORTIE
    temps=$((temps + 1))
done
