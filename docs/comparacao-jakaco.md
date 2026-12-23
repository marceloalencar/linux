# Comparação com o port LineageOS 14.1 do jakaco

Repositório: https://github.com/jakaco/lineageos-14.1-goyawifi
(Android 7.1.2 não oficial para o SM-T110, versões r1 a r7, novembro de 2026).
O kernel dele parte do 3.4.5 da Samsung
(https://github.com/T110-pmOS/linux_kernel_pxa988, commit af48ce5b),
atualizado para 3.4.113 num único patch, mais 19 patches avulsos em
`kernel/patches/`. Comparado em 2026-12-23 com o `sm-t110-all` (d709aa88f1a8),
a partir do texto publicado dos patches; nada foi testado no aparelho.

## Patches de SELinux (0008 a 0018): já estão no nosso kernel

O nosso histórico parte do topo do android-3.4 do AOSP, onde o Google já
tinha colocado essas mudanças com a autoria original. O kernel aceita
políticas até a versão 30 (`POLICYDB_VERSION_XPERMS_IOCTL`), a do Android 7.

| Patch | Commit no nosso histórico |
|---|---|
| 0008 seletores padrão | 7fea6d1240ee (Eric Paris) |
| 0009 `default_type` | 15879c08c204 (Eric Paris) |
| 0010 versão 29 (constraints) | 61776bf4d827 (Richard Haines) |
| 0011 pointer reassignment | 1a65138f7358 (Jeff Vander Stoep) |
| 0012 permissões estendidas de ioctl | 631a078dcf08 (Jeff Vander Stoep) |
| 0013 compatibilidade com userspace M | 3f3f88f18a15 (Jeff Vander Stoep) |
| 0014 regras condicionais | d9349dea3337 (Stephen Smalley) |
| 0016 auditoria de ioctl | 50d69954827f (Jeff Vander Stoep) |
| 0017 rótulos no rootfs | 9ce93ea30f57 (Stephen Smalley) |
| 0018 `wake_alarm`/`block_suspend` | já no `classmap.h` |

O 0015 adapta uma chamada à árvore dele e não se aplica à nossa.

## Patches específicos do aparelho

| Patch | Situação no nosso kernel |
|---|---|
| 0001 painel: tela branca e retorno lento do sleep | **Existe.** `Lcd_mipi2lvds_vx5b3d.c` é o da Samsung; `vx5b3d_power()` chama `i2c1_pin_changed(1)` ao desligar e nunca `i2c1_pin_changed(0)` ao ligar. |
| 0002 ramdisk de qualquer tamanho | Não se aplica: só para ramdisks reempacotados (Magisk); metade desfaz um parâmetro que só existe no kernel dele. |
| 0003 zImage alinhado a 4 bytes | Não se aplica: só para ferramentas do Magisk. |
| 0004 `WARN_ON` no alarmtimer | **Existia**, como sobra do commit da Samsung. Corrigido no `sm-t110-alarmtimer` (e386a242b4e1). |
| 0005 signal para si mesmo | **Já está**: backport do Google no android-3.4, eda77c3df940. |
| 0006 desligamento pelo PMIC | **Provável, a confirmar no teste.** O stable 3.4.50 (fc1cbc74d5de, já no `sm-t110-rebase`) deixa a CPU1 ser parada por IPI antes da escrita I2C no PMIC; o código de desligamento do goya não troca o I2C para PIO. Corrigido no `sm-t110-uio-poweroff` (6cae5ed29398), ainda sem teste no aparelho. |
| 0007 Wi-Fi: região padrão EUA e espera de 60 s | **Existe** (`moal_ioctl.c`, `moal_eth_ioctl.c` idênticos); na prática afeta o Android 7, que envia o comando `COUNTRY`. Região padrão trocada para ETSI no `sm-t110-wifi-etsi` (20b69e79435b); a espera de 60 s pela tabela de potência continua. |
| 0019 uio do decodificador de vídeo | **Existe**: a verificação de fa7b5d69efb4 (stable 3.4.71) em `drivers/uio/uio.c` impede mapear a SRAM do CODA7542, que começa no meio de uma página. Deve afetar também o Android 4. Corrigido no `sm-t110-uio-poweroff` (a67f01e853f7) com um `mmap` próprio no `uio_coda7542`, sem afrouxar o `uio.c`. |

Os patches 0001 e 0007 (parte da espera de 60 s) não têm commit upstream: só entram seguindo os
patches do jakaco, com crédito a ele, ou com correção própria. O 0006 e o
0019 receberam correções próprias.
