# Correções de segurança posteriores ao 3.4.113

Levantamento feito em 2026-12-23 sobre o `sm-t110-uio-poweroff`.

## Já cobertas antes deste branch

- Dirty COW (CVE-2016-5195): no próprio 3.4.113 (1c8544a93151).
- Topo final do AOSP android-3.4 (40bb591cb6ab, março de 2017): base do
  `sm-t110-rebase`.
- `pipe_read` OOB (CVE-2016-0774): já corrigido no nosso `fs/pipe.c`.

## Fonte

AOSP `kernel/msm`, branch `android-msm-flo-3.4-marshmallow-mr1`
(Nexus 7 2013, kernel 3.4, atualizações mensais até julho de 2016).
Das 103 diferenças desde junho de 2015, a maioria é de drivers Qualcomm
(câmera, diag, qseecom, kgsl, wlan prima) que o SM-T110 não tem. Foram
descartadas também as que tocam código que o nosso defconfig não compila:
USB host (`devio`, `usbnet`), `bcmdhd`, compress offload.

## Aplicadas no `sm-t110-security`

Cherry-picks com autor, committer e datas originais. Mainline quando
aplicava; senão o backport do Google.

| Commit | Correção | CVE | Origem |
|---|---|---|---|
| 0ed93333b150 | ARM: preservar TPIDRURW na troca de contexto e no fork | CVE-2014-9870 | backport Google (f7738390c4e5) de a4780adeefd0 |
| fc9b04b8c54e | tty: referência insegura ao ldisc em `TIOCGETD` | CVE-2016-0723 | mainline 5c17c861a357 |
| f381ff460ec8 | ALSA timer: vazamento em `snd_timer_user_ccallback` | CVE-2016-4578 | mainline 9a47e9cff994 |
| 7f6d6f631dc5 | ALSA timer: vazamento em `snd_timer_user_tinterrupt` | CVE-2016-4578 | mainline e4ec8cc8039a |
| 261d025fe4d2 | ALSA timer: vazamento em `SNDRV_TIMER_IOCTL_PARAMS` | CVE-2016-4569 | mainline cec8f96e49d9 |
| f2847b6452c6 | rtnetlink: vazamento de padding | CVE-2016-4486 | backport Google (beeda1afc161) de 5f8e44741f9f |
| 274ab3a3bd3a | ethtool: zerar `ethtool_wolinfo` | CVE-2014-9900 | mainline 5ff223e86f5a |
| d49327df9bb5 | media: zerar campos reservados de `media_link_desc` | — | Qualcomm via flo (b81f2dc78a9f) |
| e243b4a20f11 | xt_qtaguid: `%p` → `%pK` | — | Google via flo (066b75616cf9) |
| 539369294a1c | `/proc/iomem` só para root | — | Qualcomm via flo (9d2d76985c6f) |

Para o teste: o TPIDRURW é a única que mexe em código de baixo nível
(`entry-armv.S`, troca de contexto); o `/proc/iomem` é a única mudança
visível para o userspace.

## Ainda por levantar

Correções depois de julho de 2016 existem em kernels 3.4 da comunidade
(por exemplo LineageOS 14.1/15.1 para aparelhos Qualcomm 3.4), não
consultados.
