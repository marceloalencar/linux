#ifndef __ASM_ARCH_CAMERA_H__
#define __ASM_ARCH_CAMERA_H__

struct mmp_cam_pdata {
	struct clk *clk[3];	/* CCIC_GATE, CCIC_RST, CCIC_DBG clocks */
	char *name;
	int clk_enabled;
	int dphy[3];		/* DPHY: CSI2_DPHY3, CSI2_DPHY5, CSI2_DPHY6 */
	int bus_type;
	int mipi_enabled;	/* MIPI enabled flag */
	int lane;		/* ccic used lane number; 0 means DVP mode */
	int dma_burst;
	int mclk_min;
	int mclk_src;
	int mclk_div;
	int (*init_clk)(struct device *dev, int init);
	void (*enable_clk)(struct device *dev, int on);
};
int isppwr_power_control(int on);
#endif

