# Revisão dos avisos do compilador

Feita na compilação completa do `sm-t110-stable` (1521af89676f) com
`arm-eabi-4.6` e `pxa986_goyawifi_rev02_defconfig`.

- 264 avisos únicos: `dados/avisos-sm-t110-stable.txt`
- 92 que podem indicar bug, com o local: `dados/avisos-candidatos-a-bug.txt`
- Avisos depois das correções: `dados/avisos-sm-t110-fixes.txt`

Os demais são variáveis e funções sem uso, chaves faltando em
inicializadores e declarações fora do lugar, sem efeito no comportamento.

## Corrigidos no `sm-t110-fixes`

| Commit | Arquivo | Problema |
|---|---|---|
| 1bc53140e980 | `drivers/usb/gadget/mv_udc_core.c` | `ep0_req_complete()` termina sem `return`; `irq_process_tr()` sai ao receber valor diferente de zero e pode deixar de processar os outros endpoints |
| 4a441319e9fb | `drivers/marvell/marvell-telephony/drivers/citty/src/citty.c` | função `read_proc` antiga registrada como `.read` de `file_operations`; ler `/proc/tty/driver/citty` corromperia memória. Convertida para `seq_file` |
| 5d2346e77176 | `arch/arm/mach-mmp/onboard/Lcd_mipi2lvds_vx5b3d.c` | `printk` com `%s` aplicado a um índice numérico e `%` solto; imprimia "(null)" |
| 1fb2bc96ae94 | `drivers/media/video/mmp_camera.c` | `inter.pad` sem inicialização depois de um `#if 0`; latente (o goya usa `dphy3_algo = 0`) |

A compilação com as correções não tem erros nem avisos novos e elimina 7
avisos.

## Analisados e mantidos

- Macros `PMIC_GENERAL_USE_*` com valores diferentes em
  `include/linux/mfd/88pm822.h` e `88pm80x.h`: só geram aviso em
  `88pm80x_fuelgauge.c` e `88pm805-codec.c`, que não usam essas macros.
  `board-goya.c` e `88pm822.c` incluem só o header do 88PM822.
- `drivers/media/video/sr200pc20m.c`: funções `q_*` com `value =` em vez
  de `*value =` são código morto (o `g_ctrl` está comentado). Leituras de
  registrador em variáveis `u32` com ponteiro `u16 *` funcionam porque as
  variáveis começam em zero e o ARM é little-endian.
- `board-goya.c`: `irq_gpio = NULL` no rt8973 (o driver sobrescreve com
  `client->irq`) e `&i2c_accelerometer_bma255` (mesmo endereço do array).
- `samsung_camera_goya.c:535`: `return PTR_ERR(...)` em função `void`.
- `logger.c:452`: código de depuração GAF da Samsung com conversões entre
  ponteiro e inteiro; funciona em 32 bits.
- `mv_udc_core.c`: `if (ret = done(...))` é atribuição intencional.
- `pxa168fb.c`: `return 0` em `pxa168fb_shutdown()` (função `void`).
- `smsspidrv.c`: `INIT_WORK` com função `void (*)(void *)`; o argumento
  não é usado.
- `mm/slub.c`, `arch/arm/mm/alignment.c`, `include/net/ipv6.h`,
  `mm/page_alloc.c` (`sel_area`/`sel_order` no código CMA): falsos
  positivos de "may be used uninitialized" do GCC 4.6.
- Formatos de `printk` com ponteiros como `%x`, `%d` para `unsigned long`
  e argumentos a mais (`ccinet.c`, `sr200pc20m.c`, `block.c`, `sec_log.c`,
  `f_audio_source.c`, `pxa988_cp.c`): funcionam em ARM 32 bits ou só
  descartam um argumento.
- `i2c-pxa.c`: `#elif CONFIG_MACH_DEGAS` com símbolo indefinido vale 0.
- `ZRAM` seleciona `ZSMALLOC` com dependência não satisfeita: aviso de
  Kconfig sem efeito nesta configuração.
