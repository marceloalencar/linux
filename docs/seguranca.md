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

## Segunda rodada: `sm-t110-security2`

Levantamento feito em 2026-12-23 sobre o `sm-t110-wifi-etsi`, para as
correções posteriores a julho de 2016.

### Fontes

- Para descobrir as correções: kernel do Galaxy S4 no LineageOS
  (`https://github.com/LineageOS/android_kernel_samsung_jf`, branch
  `lineage-18.1`), que também é 3.4.113 e recebeu correções até abril de 2024.
  São cerca de 1.800 commits desde outubro de 2016; ficaram só os que tocam
  código que o nosso defconfig compila, que ainda não temos e que corrigem
  falhas de segurança.
- Para aplicar, em ordem de preferência: backport do stable 3.10.y
  (até 3.10.108), backport do stable 3.16.y (até 3.16.85), commit original
  do mainline e, por último, a versão do LineageOS. Os backports do stable
  já vêm adaptados a kernels antigos; três commits do mainline não
  compilavam no 3.4 por usarem `READ_ONCE`, `kmemdup_nul` e
  `ext4_has_feature_*`.

Os cherry-picks mantêm autor, committer, datas e mensagem originais. Os
adaptados à mão mantêm o autor original, têm Marcelo Alencar como committer
e uma nota `[ Marcelo Alencar: backported to 3.4: … ]`, como fazem os
mantenedores do stable.

Exceções:

- `kmemdup_nul()` (f35157417215) entrou como dependência da correção do
  SELinux.
- seccomp: a versão do LineageOS aplica sem conflito mas deixa uma `}`
  sobrando; foi usado o backport do AOSP android-3.10 (5ac4b903e458),
  aplicado com `patch -F3` porque só o contexto difere.
- `packet: handle too big packets for PACKET_V3` (dc808110bb62, 2014) é
  pré-requisito da CVE-2017-7308 e faltava no nosso tree; o conflito foi
  resolvido pondo o campo `max_frame_len` em `af_packet.c` (no 3.4 a struct
  ainda não foi movida para `internal.h`).
- shmat: a correção 95e91b831f87 foi revertida no mainline em 2018 e
  trocada por 8f89c007b6de; ficou a versão final.

### Commits da segunda rodada (61, na ordem do branch)

| Commit | Correção | CVE | Origem |
|---|---|---|---|
| a219e20bf412 | netlink: validate addr_len on bind | — | mainline 4e4b53768f1d |
| 48445143cfeb | crypto: ahash - Fully restore ahash request before completing | CVE-2017-7618 | mainline 1d9a394b97b8 |
| 4dce3d8a9a70 | crypto: hash - Fix the pointer voodoo in unaligned ahash | CVE-2017-7618 | mainline ab6bf4e5e5e4 |
| 57e097df492e | crypto: hash - Pull out the functions to save/restore request | CVE-2017-7618 | mainline 1ffc9fbd1e50 |
| c981d59274e1 | crypto: hash - Simplify the ahash_finup implementation | CVE-2017-7618 | mainline d4a7a0fbe959 |
| a2160cc69e36 | mm: migrate dirty page without clear_page_dirty_for_io etc | CVE-2016-3070 | LineageOS jf 9fef5ff82db0 |
| f7573f620339 | UPSTREAM: seccomp: always propagate NO_NEW_PRIVS on tsync | — | stable 3.10 5ac4b903e458 |
| aade1e31cca6 | unix: properly account for FDs passed over unix sockets | CVE-2013-4312 | stable 3.16 660f0e9358bc |
| 2fbe406a2c65 | unix: correctly track in-flight fds in sending process user_struct | — | LineageOS jf 4c7aad590168 |
| 93781edbe5ed | proc: prevent accessing /proc/<PID>/environ until it's ready | CVE-2016-7916 | LineageOS jf 526e9a71a2e9 |
| 473e811c49fa | netlink: Fix dump skb leak/double free | CVE-2016-9806 | LineageOS jf 953498cd4218 |
| 08ab8e489f95 | block: fix use-after-free in sys_ioprio_get() | CVE-2016-7911 | stable 3.10 0f3a4aaafa82 |
| c7775fe1d689 | ecryptfs: don't allow mmap when the lower fs doesn't support it | CVE-2016-1583 | stable 3.10 e5201134028b |
| 1738e32c48de | BACKPORT: audit: fix a double fetch in audit_log_single_execve_arg() | CVE-2016-6136 | LineageOS jf 4aa440d57ef2 |
| a432d9d9d017 | block: fix use-after-free in seq file | CVE-2016-7910 | stable 3.10 23cf0b7eeda4 |
| 41164e8aca9c | trace: resolve stack corruption due to string copy | CVE-2017-0605 | LineageOS jf c22057f0925e |
| 68f5b20fe184 | BACKPORT: posix_acl: Clear SGID bit when setting file permissions | CVE-2016-7097 | LineageOS jf 0f225bae1f20 |
| 3bbea7346284 | ANDROID: binder: Add strong ref checks | — | LineageOS jf 0c31a484e7c4 |
| 3f0a816df146 | ANDROID: binder: Clear binder and cookie when setting handle in flat binder struct | — | mainline 4afb604e2d14 |
| aeb67614175c | ALSA: info: Check for integer overflow in snd_info_entry_write() | CVE-2017-0404 | LineageOS jf bf63f9a5fd83 |
| 629af824cae4 | locking/rtmutex: Prevent dequeue vs. unlock race | — | stable 3.10 07f03860aae4 |
| d9b8a0636784 | packet: fix race condition in packet_set_ring | CVE-2016-8655 | stable 3.10 4bfb6dd77e79 |
| 3a15f833dc7f | ext4: validate s_first_meta_bg at mount time | CVE-2016-10208 | stable 3.10 188b2ebb3675 |
| 68aef53718c0 | fs/proc/array.c: make safe access to group_leader | CVE-2017-0427 | LineageOS jf 4571f878f5f9 |
| fce5836af7b9 | net: ping: check minimum size on ICMP header length | CVE-2016-8399 | stable 3.16 718d94ed1928 |
| a936299e3a3a | selinux: fix off-by-one in setprocattr | CVE-2017-2618 | stable 3.10 a71b4196a72f |
| cc92207e5236 | tcp: avoid infinite loop in tcp_splice_read() | CVE-2017-6214 | stable 3.10 452655e76305 |
| 0e783e23ff2c | packet: fix races in fanout_add() | CVE-2017-6346 | LineageOS jf 74436245d714 |
| f97f78708df0 | selinux: check for address length in selinux_socket_bind() | — | mainline e2f586bd8317 |
| 662d05bb1c54 | ping: implement proper locking | CVE-2017-2671 | stable 3.16 c3f18d2a809b |
| 167ff8e8e51a | net/packet: fix overflow in check for tp_frame_nr | CVE-2017-7308 | stable 3.10 492980ca268c |
| 4a3b96598b05 | net/packet: fix overflow in check for tp_reserve | CVE-2017-7308 | stable 3.10 a8069aeebf93 |
| c4d782fb1b20 | crypto: ahash - Fix EINPROGRESS notification callback | CVE-2017-7618 | stable 3.16 13af702256f8 |
| 5f406fe3656b | KEYS: Disallow keyrings beginning with '.' to be joined as session keyrings | CVE-2016-9604 | stable 3.10 8e728d261335 |
| 160151c6f2c4 | KEYS: Change the name of the dead type to ".dead" to prevent user access | CVE-2017-6951 | stable 3.10 5b22a8a5ba91 |
| 4df7ff4c01a7 | KEYS: fix keyctl_set_reqkey_keyring() to not leak thread keyrings | CVE-2017-7472 | LineageOS jf 60ae23c4523c |
| 7137a2a582fd | ipv6/dccp: do not inherit ipv6_mc_list from parent | CVE-2017-9077 | stable 3.16 53d48f98b800 |
| 852b36aa8031 | ipv6: Prevent overrun when parsing v6 header options | CVE-2017-9074 | LineageOS jf d0e2865d7661 |
| d44832a4122f | ipv6: Check ip6_find_1stfragopt() return value properly. | CVE-2017-9074 (complemento) | LineageOS jf f23b61f84d62 |
| b12e47e65ae6 | ipv6: fix out of bound writes in __ip6_append_data() | CVE-2017-9242 | stable 3.16 55c51263ff43 |
| 012c41add80d | alarmtimer: Rate limit periodic intervals | — | stable 3.16 c5dd0dbf0faf |
| 9663ae901023 | binder: use group leader instead of open thread | — | mainline c4ea41ba195d |
| d26eccaae939 | xfrm: policy: check policy direction value | CVE-2017-11600 | stable 3.10 7571b7478bc9 |
| af8448176726 | nl80211: check for the required netlink attributes presence | CVE-2017-12153 | stable 3.10 44ec968933c5 |
| 09636454992b | Provide a function to create a NUL-terminated string from unterminated data | — | mainline f35157417215 |
| 1d4cabbdd820 | selinux: ensure the context is NUL terminated in security_context_to_sid_core() | — | mainline ef28df55ac27 |
| c8e285cdbbea | futex: Prevent overflow by strengthen input validation | — | stable 3.16 762c02e688cd |
| 1e745840df3b | staging: android: ashmem: fix a race condition in ASHMEM_SET_SIZE ioctl | CVE-2017-13216 | stable 3.16 63aa20e4f476 |
| 4d4a6ca10cbc | selinux: KASAN: slab-out-of-bounds in xattr_getsecurity | — | stable 3.16 1fade11efe36 |
| b471f87df8b5 | alarmtimer: Prevent overflow for relative nanosleep | — | stable 3.16 b396dc52e302 |
| b12bb4bb361f | futex: Ensure that futex address is aligned in handle_futex_death() | — | stable 3.16 c5f75dd9f7d5 |
| f2d33d8d5742 | af_packet: set defaule value for tmo | CVE-2019-20812 | stable 3.16 8c1a8e6dba6a |
| c42cc8489e41 | cfg80211: add missing policy for NL80211_ATTR_STATUS_CODE | CVE-2020-27068 | mainline ea75080110a4 |
| 0cc9d7fe159a | Bluetooth: Properly check L2CAP config option output buffer length | CVE-2017-1000251 | adaptado à mão de e860d2c904d1 |
| 0c7b2dd1a871 | packet: handle too big packets for PACKET_V3 | — | mainline dc808110bb62 (conflito resolvido) |
| d5f52405e37f | net/packet: fix overflow in check for priv area size | CVE-2017-7308 | stable 3.10 56bc42d0db99 |
| 297f19534071 | net/packet: refine check for priv area size | — | stable 3.16 e8f022fd94c9 |
| 420ddbeb1538 | ipc/shm: fix shmat() nil address after round-down when remapping | CVE-2017-5669 (versão final da correção) | adaptado à mão de 8f89c007b6de |
| 4fb3a01717a8 | tmpfs: clear S_ISGID when setting posix ACLs | CVE-2016-7097 | adaptado à mão de 497de07d89c1 |
| 9418351695f9 | fs: limit filesystem stacking depth | CVE-2014-9922 | adaptado à mão de 69c433ed2ecd |
| a12048342a21 | sdcardfs: limit stacking depth | CVE-2014-9922 | LineageOS jf fe6ad04f043a |

Para o teste: o Bluetooth (BlueBorne) e o shmat são adaptações manuais;
o limite de empilhamento recusa montar ecryptfs ou sdcardfs sobre mais de
um nível de sistema de arquivos empilhado.

### Não se aplicam ao nosso código

| Correção | Motivo |
|---|---|
| alarm-dev: vazamento em `alarm_ioctl()` (e919b86c3b01) | todos os tipos inicializam `tmp_time` antes do `copy_to_user` |
| `SO_SNDBUFFORCE`/`SO_RCVBUFFORCE` com sinal (b98b0bc8c431) | o `sock.c` é anterior ao `max_t(u32, …)` que criou o bug |
| ring-buffer: overflow em `ring_buffer_resize()` (59643d1535eb) | função anterior ao 3.5 (com mudanças da Marvell); em ARM 32 bits o patch não muda o overflow do `DIV_ROUND_UP` |
| oom: UAF em `oom_kill_process()` (cefc7ef3c87d) | no 3.4 a função roda inteira sob `tasklist_lock`, sem o `put_task_struct` que entrou no 3.8 |
| binder: UAF ao liberar buffer (a370003cc301) | o binder antigo usa a trava global `binder_lock`; a corrida é das travas finas do binder novo |
| sdcardfs: CVE-2018-9514 e CVE-2018-9515 | o sdcardfs antigo da Samsung chama `OVERRIDE_CRED` no início das funções, antes de qualquer trava, e não troca `current->fs` |

## Terceira rodada (mesmo branch, 13 commits a mais)

Feita em 2026-12-23. A conferência dos CVEs da tabela acima (NVD e
rastreadores da Red Hat, Debian e Ubuntu) confirmou todos e mostrou que a
correção do ext4 (CVE-2016-10208) tem uma continuação (2ba3e6e8afc9, "fix
fencepost"); sem ela o kernel pode recusar montar partições ext4 válidas.

Depois foram revistos os commits do LineageOS sem marcação de CVE nem de
stable que tocam código que compilamos (165 com cara de correção). A maioria
ficou de fora: código de 2012–2013 que o nosso tree já tem em outra versão,
recursos que não temos (`su` embutido, permissões por montagem, timerslack,
memfd) ou correções revertidas depois.

| Commit | Correção | Origem |
|---|---|---|
| 96909de41467 | ext4: fix fencepost in s_first_meta_bg validation (complemento da CVE-2016-10208) | stable 3.10 77bd57e66e07 |
| 12fc0370b9e0 | xt_qtaguid: corrida em `if_tag_stat_update` | LineageOS jf 3e8f73497c5b |
| 625c11f7447d | xt_qtaguid: use-after-free (2021) | AOSP android-3.18 d674148468d0 |
| 9a5d4a2a6ec2 | qtaguid: use-after-free com `tag_ref_tree` (2017) | AOSP android-3.18 22c24eea301b (aplicado com `patch -F3`; travas revistas, iguais ao original) |
| 5c3050374b59 | HID: leitura fora dos limites | stable 3.16 e137da9c2207 |
| b13826372900 | ashmem: validação do tamanho no mmap | mainline 8632c614565d |
| 3ee87df1eb34 | tty: ldisc reaproveitando campos antigos | stable 3.10 67de5f0a4a9a |
| deef874ddf9d | SELinux: crash sem política carregada (caso do Android 4.2 com SELinux ligado) | mainline 4b14752ec4e0 |
| e8c45c5dc54d | SELinux: crash com política inválida | mainline 5b0e7310a2a3 |
| f7fdbcb39701 | netfilter: `%p` → `%pK` | LineageOS jf de0c68de303b |
| 12a71d51fe51 | vmalloc: overflow com alinhamento grande | mainline afd07389d3f4 |
| ea75980b2b26 | `recvmmsg` não devolvia o erro do socket | stable 3.10 0b5240c45e20 |
| e7a6cf9b9aac | binder: `%p` → `%pK` nos endereços do kernel | adaptado à mão de 9b239d685a6c (LineageOS jf) |

Descartadas depois de testadas: duas correções do gadget USB do Android
(14e4fff0470b, que verifica `dev` depois de já usá-lo, e 60298c69c9fa, que
mexe na ligação do FunctionFS).

O gcc 4.6 dá três avisos novos de "pode estar não inicializada" no
`xt_qtaguid.c` (falso positivo; o código é o mesmo do android-3.18).

## Ainda por levantar

Drivers que só o SM-T110 tem (Marvell, Samsung) não recebem correções de
nenhuma dessas fontes; uma auditoria dos `ioctl` deles seria manual.
