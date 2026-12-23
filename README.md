# Kernel do Samsung Galaxy Tab 3 Lite (SM-T110) — notas e ferramentas

Este branch (`sm-t110-docs`) não tem código do kernel. Ele guarda a
documentação do trabalho de reconstrução do histórico e de atualização do
kernel do SM-T110, e os scripts usados nele.

- Aparelho: Galaxy Tab 3 Lite Wi-Fi, "goyawifi", Marvell PXA986/PXA988.
- Kernel original da Samsung: Linux 3.4.5 (pacote Opensource da Samsung).
- defconfig: `pxa986_goyawifi_rev02_defconfig`.

## Branches

| Branch | Topo | Conteúdo |
|---|---|---|
| `sm-t110-android-3.4` | 54c369100c0f | árvore original da Samsung (histórico) |
| `sm-t110-split` | 6e14dd74d305 | histórico reconstruído: commits upstream com autoria original e o restante da Samsung em commits por área |
| `sm-t110-topics` | 7ed5d2037c5f | o código da Samsung dividido em commits temáticos |
| `sm-t110-rebase` | 7d929ed3e4c0 | android-3.4 (3.4.67) + commits da Samsung limpos + 4 commits de adaptação |
| `sm-t110-stable` | 1521af89676f | merges das tags v3.4.68 a v3.4.113, uma por merge |
| `sm-t110-fixes` | 1fb2bc96ae94 | correções de bugs achados nos avisos do compilador |
| `sm-t110-ion` | f2aef309e3ff | driver ION do android-3.4 com as mudanças da Marvell |
| `sm-t110-android7-config` | 3edc28fa1854 | defconfig com SELinux, audit e seccomp-bpf (requisitos do Android 7) |
| `sm-t110-all` | d709aa88f1a8 | `sm-t110-fixes` + android7-config + ION, em sequência linear |
| `sm-t110-alarmtimer` | e386a242b4e1 | `sm-t110-all` + remoção do `WARN_ON` que a Samsung trouxe de volta no alarmtimer |
| `sm-t110-uio-poweroff` | 6cae5ed29398 | `sm-t110-alarmtimer` + mmap da SRAM de vídeo no `uio_coda7542` + desligamento do PMIC com I2C em PIO |
| `sm-t110-security` | 539369294a1c | `sm-t110-uio-poweroff` + 10 correções de segurança posteriores ao 3.4.113 (ver docs/seguranca.md) |
| `sm-t110-wifi-etsi` | 20b69e79435b | `sm-t110-security` + região Wi-Fi ETSI (canais 1 a 13) para países fora da tabela do driver |
| `sm-t110-security2` | e7a6cf9b9aac | `sm-t110-wifi-etsi` + 74 correções de segurança posteriores a julho de 2016 (ver docs/seguranca.md) |
| `sm-t110-android7-config2` | 609f2f5994e7 | `sm-t110-security2` + opções do `android-base.cfg` do AOSP para o Android 7 (a lista das opções e das que faltam no 3.4 está na mensagem do commit) |

`sm-t110-fixes`, `sm-t110-ion` e `sm-t110-android7-config` partem todos do
`sm-t110-stable`. O `sm-t110-all` junta os três em sequência: as correções,
depois 352d154da946 (SELinux, audit e seccomp) e por fim d709aa88f1a8 (ION).
Os branches separados foram mantidos.

### Ordem de teste sugerida no aparelho

Cada degrau soma ao anterior; se um falhar e o anterior funcionar, a causa
está no que esse degrau acrescentou.

1. `sm-t110-rebase` (com o Android 4.x original)
2. `sm-t110-stable`
3. `sm-t110-fixes`
4. 352d154da946 no `sm-t110-all` (o SELinux sobe em modo permissivo por padrão: `CONFIG_SECURITY_SELINUX_DEVELOP`)
5. `sm-t110-all` (ION)
6. `sm-t110-alarmtimer` (some o stack trace do `WARN_ON` no `dmesg` ao suspender)
7. `sm-t110-uio-poweroff` (vídeo com decodificação por hardware; o tablet deve desligar de verdade pelo menu)
8. `sm-t110-security` (se houver instabilidade, suspeitar primeiro do TPIDRURW, que mexe na troca de contexto)
9. `sm-t110-wifi-etsi` (redes nos canais 12 e 13 devem aparecer)
10. `sm-t110-security2` (testar Bluetooth, cartão SD e mídia, que passam por L2CAP, sdcardfs e ecryptfs)
11. `sm-t110-android7-config2` (testar áudio e rede: entram cgroups com agendamento de tempo real e os módulos de netfilter)

## Regras seguidas

- Commits upstream mantêm o hash original sempre que possível. Quando não
  dá, mantêm autor, committer, datas e mensagem originais, mais apenas a
  linha "(cherry picked from commit …)".
- Só entram commits com autoria original; nada de commits parciais.
- Commits nossos usam Marcelo Alencar como autor e committer.
- Quando upstream e Samsung aplicam a mesma correção, fica o código upstream.
- Patches de listas de e-mail vêm só dos espelhos git do lore
  (`https://lore.kernel.org/<lista>/<época>`), nunca da interface web.

## Como compilar

Compilador: `arm-eabi-4.6` do AOSP
(`https://android.googlesource.com/platform/prebuilts/gcc/linux-x86/arm/arm-eabi-4.6`,
tag `android-4.4_r1`).

O Perl moderno rejeita `defined(@val)` em `kernel/timeconst.pl`. O script
`tools/build/perl-wrapper` corrige isso sem mexer na árvore: copie-o como
`perl` para um diretório e coloque esse diretório no começo do `PATH`.

```sh
export PATH=<dir-do-wrapper>:$PATH ARCH=arm CROSS_COMPILE=<toolchain>/bin/arm-eabi-
make O=out pxa986_goyawifi_rev02_defconfig
make O=out -j4
```

Resultado: zImage de cerca de 3,8 MB no `sm-t110-stable` e 3,9 MB no
`sm-t110-all`, com 20 módulos.

## Etapas do trabalho

### 1. Reconstrução do histórico (`sm-t110-split`)

A árvore da Samsung foi comparada com o AOSP `kernel/common`
(`deprecated/android-3.4`, base 29f10ea7fd02), com o mainline e o stable
3.4.y, e com históricos públicos da Marvell e de outros fornecedores.
Os commits encontrados foram reaplicados com a autoria original; o que
sobrou ficou em commits "Samsung SM-T110 Opensource" por área.
Scripts em `tools/historia/` (pontuação de commits candidatos, aplicação
adaptativa, auditoria de posicionamento dos hunks).

Fontes usadas:

- AOSP kernel/common: https://android.googlesource.com/kernel/common
- Mainline e stable: https://git.kernel.org/
- BSP Marvell 3.14: https://github.com/jgsun/mrvl-3.14 e
  https://android.googlesource.com/platform/hardware/bsp/kernel/marvell/pxa-v3.14
- BSP Marvell 3.0 (Dell Wyse "Ariel", MMP3):
  https://git.kernel.org/pub/scm/linux/kernel/git/lkundrak/linux-mmp3-dell-ariel.git
- exFAT: https://github.com/bkuhn/exfat
- InvenSense MPU IIO: AOSP kernel/exynos (manta 3.4)
- Marvell mlan/moal (SD8797): kernels NVIDIA Tegra
- Patches de listas: espelhos git do lore.kernel.org

### 2. Rebase para o topo do android-3.4 (`sm-t110-rebase`)

Os commits temáticos foram reaplicados em cima do android-3.4 (3.4.67).
Scripts em `tools/rebase/`; `tools/rebase/resolucoes/` guarda os arquivos
de resolução de conflito por commit.

As remoções do logger (c611e8535564) e do alarm-dev (e2f192e02955) feitas
no android-3.4 em 2015 foram revertidas, porque o Android 4.x original
precisa de `/dev/log/*` e `/dev/alarm`. Esses reverts podem sair quando o
aparelho passar para Android 5.0 ou mais novo.

Depois, `tools/limpeza/` tirou dos commits da Samsung os hunks que só
mudavam espaços ou comentários (somente em .c/.h; em Kconfig a indentação
tem significado). A variante de ashmem da Samsung e uma regressão no
`signal.c` (`ptrace_signal_wake_up`, CVE-2013-0871) foram revertidas.

### 3. Stable 3.4.68 → 3.4.113 (`sm-t110-stable`)

Uma tag por merge, com compilação incremental depois de cada uma
(`tools/stable/step.sh`). Conflitos resolvidos com `tools/stable/pick.py`
e cada merge fechado por `tools/stable/fin.sh`, que registra na mensagem a
lista de arquivos em conflito e como cada um foi resolvido. Para ver as
resoluções:

```sh
git log --merges --format='%h %s%n%b' sm-t110-rebase..sm-t110-stable
```

Dois merges sem conflito quebravam a compilação e foram corrigidos no
próprio merge: v3.4.71 (API brlock do `vfsmount_lock` em `dcache.c`) e
v3.4.107 (`d_u.d_child` → `d_child` em `arch/arm/plat-pxa/clock.c`).

### 4. Revisão dos avisos do compilador (`sm-t110-fixes`)

Ver [docs/revisao-avisos.md](docs/revisao-avisos.md).

### 5. Android mais novo

Ver [docs/android-novo-sm-t110.md](docs/android-novo-sm-t110.md).
Resumo: com kernel 3.4, o alvo realista é o Android 7.1. A partir do
Android 9 o kernel precisa ser 3.18, 4.4 ou 4.9 no mínimo.

### 6. Comparação com o port LineageOS 14.1 do jakaco

Ver [docs/comparacao-jakaco.md](docs/comparacao-jakaco.md).

### 7. Correções de segurança posteriores ao 3.4.113

Ver [docs/seguranca.md](docs/seguranca.md).

## Observações sobre os scripts

Os scripts foram escritos para uma sessão específica e têm caminhos
absolutos fixos (`/tmp/claude-0/s/726407945954/scratchpad/...`). Ajuste as
variáveis `S`, `R`, `C` no início de cada um antes de reutilizar.

Armadilha: neste repositório `git rev-list A..B --count` dá números
errados (por exemplo 5929 em vez de 2620). A causa provável são as datas
antigas dos commits reconstruídos; use comparação de conjuntos ou
`git merge-base --is-ancestor`.
