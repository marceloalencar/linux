#ifndef __LINUX_I2C_FT5306_TOUCH_H
#define __LINUX_I2C_FT5306_TOUCH_H

#include <linux/input.h>

/* linux/i2c/ft5306_touch.h */

struct ft5306_touch_platform_data {
	int (*power)(struct device *dev, int);
	void (*reset)(void);
	u32 (*keypad)(u16, u16, u16, u16);
	int abs_x_max;
	int abs_y_max;
	int abs_flag;
	int virtual_key;
	int (*set_virtual_key)(struct input_dev *);
};

#endif
