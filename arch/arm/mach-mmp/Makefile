#
# Makefile for Marvell's PXA168 processors line
#

obj-y				+= common.o clock.o devices.o time.o irq.o

# SoC support
obj-$(CONFIG_CPU_PXA168)	+= pxa168.o irq.o clock.o time.o
obj-$(CONFIG_CPU_PXA910)	+= pxa910.o irq.o clock.o sram.o time.o
obj-$(CONFIG_CPU_PXA988)	+= pxa988.o clock-pxa988.o wakeupgen.o sram.o time.o \
acpuclock-pxa988.o dvfs-pxa988.o gpio-edge.o helpfunc_v7.o pxa988_lowpower.o reset-pxa988.o
obj-$(CONFIG_CPU_PXA1088)	+= pxa988.o clock-pxa988.o wakeupgen.o sram.o \
acpuclock-pxa988.o dvfs-pxa988.o gpio-edge.o helpfunc_v7.o pxa988_lowpower.o reset-pxa988.o

ifeq ($(CONFIG_APB_LOCALTIMER),y)
obj-$(CONFIG_CPU_PXA1088)       += time-apb.o
else
obj-$(CONFIG_CPU_PXA1088)       += time.o
endif

obj-$(CONFIG_CPU_MMP2)		+= mmp2.o sram.o irq.o clock.o time.o
obj-$(CONFIG_CPU_MMP3)		+= mmp3.o irq-mmp3.o clock-mmp3.o time.o\
sram.o
obj-$(CONFIG_CPU_EDEN)		+= eden.o sram.o clock-eden.o reset-eden.o helpfunc_v7.o time-eden.o
ifeq ($(CONFIG_CPU_EDEN),y)
ifeq ($(CONFIG_GIC_BYPASS),y)
obj-y				+= irq-eden-icu.o
else
obj-y				+= irq-eden.o
endif
endif

ifeq ($(CONFIG_SMP),y)
obj-$(CONFIG_CPU_MMP3)		+= platsmp.o mmp3_headsmp.o reset-mmp3.o
obj-$(CONFIG_CPU_PXA988)	+= platsmp.o pxa988_headsmp.o
obj-$(CONFIG_CPU_PXA1088)	+= platsmp.o pxa988_headsmp.o
obj-$(CONFIG_CPU_EDEN)		+= platsmp.o eden_headsmp.o
endif

ifeq ($(CONFIG_PM),y)
obj-$(CONFIG_CPU_PXA910)	+= pm-pxa910.o
obj-$(CONFIG_CPU_MMP2)		+= pm-mmp2.o
obj-$(CONFIG_CPU_PXA988)	+= sleep-pxa988.o
obj-$(CONFIG_CPU_PXA1088)	+= sleep-pxa988.o
obj-$(CONFIG_CPU_EDEN)		+= pm-eden.o
endif

ifeq ($(CONFIG_CPU_IDLE),y)
obj-$(CONFIG_CPU_PXA988)	+= cpuidle-pxa988.o
obj-$(CONFIG_CPU_PXA1088)	+= cpuidle-pxa988.o
endif

ifeq ($(CONFIG_SUSPEND),y)
obj-$(CONFIG_CPU_PXA988)        += pm-pxa988.o
obj-$(CONFIG_CPU_PXA1088)        += pm-pxa988.o
endif

# fake system off feature base on suspend
obj-$(CONFIG_FAKE_SYSTEMOFF)	+= fake-sysoff.o

# board support
obj-$(CONFIG_MACH_ASPENITE)	+= aspenite.o
obj-$(CONFIG_MACH_ZYLONITE2)	+= aspenite.o
obj-$(CONFIG_MACH_AVENGERS_LITE)+= avengers_lite.o
obj-$(CONFIG_MACH_TAVOREVB)	+= tavorevb.o
obj-$(CONFIG_MACH_TTC_DKB)	+= ttc_dkb.o
obj-$(CONFIG_MACH_BROWNSTONE)	+= brownstone.o
obj-$(CONFIG_MACH_FLINT)	+= flint.o
obj-$(CONFIG_MACH_MARVELL_JASPER) += jasper.o
obj-$(CONFIG_MACH_MMP_DT)	+= mmp-dt.o
obj-$(CONFIG_MACH_MMP2_DT)	+= mmp2-dt.o
obj-$(CONFIG_MACH_TETON_BGA)	+= teton_bga.o
obj-$(CONFIG_MACH_GPLUGD)	+= gplugd.o
