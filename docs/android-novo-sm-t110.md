# SM-T110: o que o kernel precisa para um Android mais novo

Base analisada: branch `sm-t110-ion` (kernel 3.4.67, android-3.4 + Samsung + porte do ION),
com `pxa986_goyawifi_rev02_defconfig`. O aparelho saiu de fábrica com Android 4.2.2.

Legenda: ✅ já tem · ⚙️ o código existe, falta ligar na configuração · 🔧 precisa de backport · ❌ inviável no 3.4

## Resumo

| Versão do Android | Situação do kernel | O que falta |
|---|---|---|
| 4.4 KitKat | ⚙️ fácil | Ativar SELinux. Atualizar o galcore se usar blobs de GPU do 4.4 |
| 5.x Lollipop | ⚙️ fácil | SELinux em modo enforcing. Logger e `/dev/alarm` passam a ser opcionais |
| 6.0 Marshmallow | ⚙️ fácil | Nada além do 5.x (o SELinux com permissões de ioctl já é suportado) |
| 7.x Nougat | ⚙️ fácil | Ativar seccomp-bpf (o código já está na árvore) |
| 8.x Oreo | 🔧 trabalhoso | Binder com vários devices (binder, hwbinder, vndbinder), HARDENED_USERCOPY, seccomp em todos os apps |
| 9 a 11 | ❌ / 🔧🔧 | Mesmo atualizando, exigem kernel ≥ 3.18 (matriz VINTF `legacy`). Do 12 em diante, ≥ 5.10 |

**Alvo realista: Android 7.1.** O 8.1 é possível com o backport do binder. Do 9 em diante, o
esforço no kernel deixa de compensar no 3.4.

Na prática, o limite maior costuma estar fora do kernel: nos binários proprietários do
userspace (GPU Vivante, câmera, áudio, Wi-Fi/BT Marvell). Os do 4.2 dificilmente funcionam
num Android bem mais novo.

## Por versão

### Android 4.4
- **SELinux:** a configuração atual nem tem SELinux. O kernel KitKat do SM-T210 (mesmo SoC,
  remoto `pxa986/sm-t210_eur_kk_opensource`) liga:
  `CONFIG_SECURITY=y`, `CONFIG_AUDIT=y`, `CONFIG_SECURITY_SELINUX=y`,
  `CONFIG_SECURITY_SELINUX_DEVELOP=y`, `CONFIG_DEFAULT_SECURITY_SELINUX=y`,
  `CONFIG_EXT4_FS_SECURITY=y`. O código está todo na árvore ⚙️.
- **Driver de GPU (galcore):** o T110 tem a versão 4.6.9 build 4651, e o T210 KitKat tem a
  4.6.9 build 8290. O driver do kernel precisa casar com os binários de GPU do userspace. Se
  forem usados binários de um aparelho PXA986 com 4.4, é preciso trazer o galcore
  correspondente (está no remoto do T210) 🔧.

### Android 5.0 / 5.1
- **Logger:** o 5.0 troca o `/dev/log/*` pelo logd, que é userspace. O driver logger fica
  opcional, e os reverts que reintroduziram logger e alarm-dev podem sair.
- **Alarmes:** o AlarmManager usa timerfd com `CLOCK_BOOTTIME_ALARM`/`CLOCK_REALTIME_ALARM`
  quando o `/dev/alarm` não existe. O timerfd com alarmes já está na árvore ✅.
- **SELinux em enforcing:** é obrigatório para o CTS, e o init do 5.0 carrega a política na
  inicialização. Basta a configuração do item anterior ⚙️.
- **ART:** não exige nada do kernel.

### Android 6.0
- **Permissões de ioctl no SELinux:** a política do 6.0 usa a versão 30 (ioctl xperms). O
  kernel já suporta (`POLICYDB_VERSION_XPERMS_IOCTL`) ✅.
- **Armazenamento adotável:** usa dm-crypt, que já está ligado ✅. O sdcardfs e o FUSE também ✅.

### Android 7.0 / 7.1
- **seccomp-bpf:** o mediaextractor e o mediacodec rodam com filtro seccomp. A árvore já tem
  `HAVE_ARCH_SECCOMP_FILTER`, `SECCOMP_FILTER_FLAG_TSYNC`, a syscall `seccomp()` e
  `PR_SET_NO_NEW_PRIVS` (backports do android-3.4) ✅. Falta ligar `CONFIG_SECCOMP=y` e
  `CONFIG_SECCOMP_FILTER=y` na configuração ⚙️.
- **cpusets:** o ActivityManager usa, se houver. `CONFIG_CPUSETS` existe ⚙️ (opcional).
- **Criptografia por arquivo (FBE):** não existe no 3.4 (ext4 crypto). É opcional: dá para
  usar criptografia de disco inteiro (FDE) com dm-crypt.

### Android 8.0 / 8.1
- **Binder:** o fragmento oficial de configuração do Oreo (`kernel/configs`, `o/android-3.18`)
  exige `CONFIG_ANDROID_BINDER_DEVICES=binder,hwbinder,vndbinder`. A árvore tem o binder antigo
  (protocolo 7, um único `/dev/binder`), então seria preciso trazer o driver do android-3.18 🔧.
  - **Correção:** a primeira versão deste documento dizia que o 8 abandonou a ABI de 32 bits.
    Está errado: aparelhos com SoC de 32 bits continuaram no protocolo 7 no Oreo. A ABI de
    64 bits passou a ser obrigatória só para aparelhos **lançados** com o 9.
- **`CONFIG_HARDENED_USERCOPY`:** também está no fragmento do Oreo e não existe no 3.4 🔧.
- **seccomp em todos os apps:** o zygote do 8.0 instala filtro seccomp nos apps; depende do
  item do 7.0 ⚙️.

### Android 9 em diante
- Pelos fragmentos oficiais de `kernel/configs`, os kernels aceitos para aparelhos **lançados**
  com cada versão são: 8.x → 3.18, 4.4, 4.9; 9 → 4.4, 4.9, 4.14; 10 → 4.9, 4.14, 4.19;
  11 → 4.14, 4.19, 5.4.
- Para aparelhos que **atualizam**, a regra está nas matrizes de compatibilidade do framework
  (VINTF, `hardware/interfaces/compatibility_matrices`). No 9, no 10 e no 11, até a matriz
  `legacy`, a dos aparelhos lançados antes do Oreo como o T110, aceita só kernels 3.18, 4.4 e
  4.9, com os requisitos do Oreo ("legacy uses O kernel requirements"). Ou seja, oficialmente,
  do 9 ao 11 é preciso kernel ≥ 3.18 mesmo atualizando. A verificação é do VINTF/VTS, e ROMs
  não oficiais costumam contorná-la, mas isso indica o que o userspace espera do kernel.
- A página atual "Android common kernels" do source.android.com só cobre o Android 12 em diante
  (kernels 5.10+), e o 12 exige pelo menos o android12-5.10.
- Os recursos que passam a ser esperados não existem no 3.4:
  - eBPF para estatísticas de rede (substituindo o `xt_qtaguid`);
  - `uid_sys_stats`;
  - schedtune/uclamp;
  - ext4 quota e casefold;
  - pidfd, e outros.
- ❌ Inviável sem, na prática, trocar a versão do kernel.

## Ordem sugerida de trabalho

1. **Agora, sem risco** (num branch próprio): ligar SELinux, audit e seccomp-bpf no defconfig
   e conferir a compilação. Os reverts do logger e do alarm-dev continuam, para o 4.2 seguir
   funcionando.
2. **Ao escolher a versão alvo:** definir a fonte dos binários de userspace (os do 4.2 do
   próprio T110, ou os do T210/Lite KitKat) e alinhar o galcore a eles.
3. **Para 5.0+:** remover os 3 reverts (logger e alarm-dev). As mensagens desses commits já
   registram que podem ser removidos.
4. **Só se o alvo for 8.x:** backport do binder do android-3.18, mais `getrandom` e
   `memfd_create`.

## Verificação (feita depois da primeira versão)

| Afirmação | Situação | Fonte |
|---|---|---|
| SM-T110 saiu com 4.2.2 e não teve atualização oficial | ✅ confirmada (último firmware: T110XXUBNH1, 4.2.2, agosto de 2014) | Wikipedia, SamMobile |
| SELinux parcial no 4.4 (installd, netd, vold, zygote) e enforcing total no 5.0 | ✅ confirmada | source.android.com/docs/security/features/selinux |
| logd substitui o logger no 5.0 | ✅ confirmada: `logd` aparece no system/core 5.0, e o liblog só usa o logger do kernel com `TARGET_USES_LOGD=false` | código AOSP `android-5.0.0_r1` |
| AlarmManager usa timerfd sem `/dev/alarm` a partir do 5.0 | ✅ confirmada: o 4.4 só abre `/dev/alarm`, e o 5.0 tem `init_timerfd()` | frameworks/base `android-4.4_r1` vs `android-5.0.0_r1` |
| Política SELinux versão 30 no 6.0 | ✅ confirmada (`POLICYVERS ?= 30` no 6.0; era 26 no 5.1). O kernel aceita até 30 | external/sepolicy |
| seccomp obrigatório no 7.0 (mediaextractor) | ✅ confirmada | blog de segurança do Google (2016), patch do kernel de 2016 |
| seccomp em todos os apps no 8.0 | ✅ confirmada | Android Developers Blog, "Seccomp filter in Android O" (2017) |
| Oreo abandona o binder de 32 bits | ❌ **errada**: a exigência veio para aparelhos lançados com o 9 | LKML 2017–2018 (Martijn Coenen) |
| Oreo exige hwbinder/vndbinder | ✅ confirmada, para aparelhos lançados com o 8. Para atualização, não confirmei | kernel/configs `o/android-3.18` |
| Kernel mínimo 3.18 para atualizar no 9/10/11 | ✅ confirmada: a matriz `legacy` aceita só 3.18, 4.4 e 4.9 | hardware/interfaces `pie-release`, `android10-release`, `android11-release` |
| `getrandom()`/`memfd_create()` recomendados no 8 | ❌ sem evidência; removida | kernel/configs não exige |
| galcore: T110 build 4651, T210 KitKat build 8290 | ✅ conferida no código | árvore local |
