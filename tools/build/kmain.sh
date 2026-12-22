#!/bin/bash
# Per-commit compile test of sm-t110-split history (no commits, scratch worktree only).
S=/tmp/claude-0/s/726407945954/scratchpad; W=$S/ki; OUT=$S/kmain.tsv
export PATH=$S/pbin:$PATH ARCH=arm CROSS_COMPILE=$S/tc/bin/arm-eabi-
cd /home/user/linux; [ -d $W ] || git worktree add -q --detach $W 29f10ea7fd02
cd $W
OPTS="MMC MMC_SDHCI MMC_SDHCI_PLTFM MMC_SDHCI_PXAV3 MMC_SDHCI_PXAV2 USB_GADGET USB_MV_UDC USB_EHCI_HCD USB_EHCI_MV USB_MV_OTG MFD_88PM800 MFD_88PM805 MFD_88PM860X REGULATOR REGULATOR_88PM800 INPUT_MISC INPUT_88PM80X_ONKEY RTC_CLASS RTC_DRV_88PM80X RTC_DRV_PXA PM_DEVFREQ CPU_FREQ ECRYPT_FS IIO STAGING ANDROID ION SPI SPI_PXA2XX MTD MTD_NAND MTD_NAND_PXA3xx DMADEVICES MMP_TDMA MEDIA_SUPPORT VIDEO_DEV VIDEO_V4L2 SOC_CAMERA I2C I2C_PXA POWER_SUPPLY BATTERY_88PM860X CHARGER_88PM860X FB FB_MMP MMP_DISP GPIO_PXA SND SND_SOC COMPACTION CMA EXT4_FS CHARGER_ISL9226 MMC_TMIO"
: > $OUT
for c in $(cat $S/kariel_list.txt); do
  mapfile -t fs < <(git -C /home/user/linux show --format= --name-only --diff-filter=AM $c | grep -E '\.c$' | grep -v '^drivers/marvell/')
  [ ${#fs[@]} -eq 0 ] && continue
  git -C /home/user/linux cat-file -e $c:Makefile 2>/dev/null || { echo -e "$c\tSKIP-nao-kernel" >> $OUT; continue; }
  git checkout -q --detach $c 2>$S/ki_co.txt || { echo -e "$c\tSKIP-checkout\t$(head -1 $S/ki_co.txt)" >> $OUT; continue; }
  if [ ! -f .config ]; then make -s pxa910_defconfig >/dev/null 2>&1; for o in $OPTS; do ./scripts/config --enable $o 2>/dev/null; done; fi
  yes '' | make -s oldconfig >/dev/null 2>&1; make -s -j4 prepare scripts >/dev/null 2>&1
  fails=()
  for f in "${fs[@]}"; do [ -f "$f" ] || continue; d=$(dirname $f); [ -f $d/Makefile ] || [ -f $d/Kbuild ] || continue
    o=${f%.c}.o; rm -f $o
    if make -s -j4 $o > $S/ki_err.txt 2>&1; then echo -e "$c\tOK\t$f" >> $OUT
    else cp $S/ki_err.txt $S/ki_err_${c:0:12}_$(echo $f | tr / _).txt; fails+=("$f"); fi
  done
  if [ ${#fails[@]} -gt 0 ]; then
    git checkout -q --detach $c^ 2>/dev/null; yes '' | make -s oldconfig >/dev/null 2>&1; make -s -j4 prepare scripts >/dev/null 2>&1
    for f in "${fails[@]}"; do o=${f%.c}.o; rm -f $o
      if [ ! -f "$f" ]; then echo -e "$c\tFAIL-novo\t$f" >> $OUT
      elif make -s -j4 $o >/dev/null 2>&1; then echo -e "$c\tREGRESSAO\t$f" >> $OUT
      else echo -e "$c\tFAIL-ja-antes\t$f" >> $OUT; fi
    done
  fi
done
echo FIM >> $OUT
