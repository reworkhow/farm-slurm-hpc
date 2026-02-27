# Farm Ops, Access, and Support (UC Davis)

Use this reference when requests involve onboarding, cluster access issues, software availability, data transfer, storage checks, or policy-related guidance.

## Core Links

- FAQ: https://hpc.ucdavis.edu/faq
- Help docs: https://hpc.ucdavis.edu/helpdocs
- Slurm docs: https://slurm.schedmd.com/documentation.html
- Slurm man index: https://slurm.schedmd.com/man_index.html
- ServiceHub HPC knowledge base: https://servicehub.ucdavis.edu/servicehub?id=ucd_kb_view2&sys_id=ff8af661dbeca4d4091af592ba9619d5&spa=1
- Farm rates: https://hpc.ucdavis.edu/rates

## Help and Ticketing

- Email: `hpc-help@ucdavis.edu`
- Track open tickets: ServiceHub -> My Stuff at https://servicehub.ucdavis.edu/

## Account Request and Access

- Access request KB: https://servicehub.ucdavis.edu/servicehub?id=ucd_kb_article&sysparm_article=KB0007236
- For this group, request `FARM` and use sponsor `Hao Cheng`.
- Typical access flow:
1. Generate an SSH key pair (`ssh-keygen` on Linux/macOS).
2. Submit the public key in the request form.
3. Log in with `ssh <username>@farm.cse.ucdavis.edu` after provisioning.
- Alias-style login used in this skill context: `ssh farm`.
- Permission denied troubleshooting KB:
  https://servicehub.ucdavis.edu/servicehub?id=ucd_kb_view2&sys_id=6c7f491a1bf764104690ea04604bcb53&spa=1

## Modules and Software

- Discover modules:
```bash
module avail
module avail -l | grep -i <moduleName>
```
- Load/unload:
```bash
module load <module/version>
module unload <module/version>
```
- Keep loaded modules minimal to reduce conflicts.
- If software is missing, email `hpc-help@ucdavis.edu` with name, version, and install/source link.

## Data Transfer

- Local -> Farm:
```bash
scp -r local-directory username@farm.cse.ucdavis.edu:~/destination/
```
- Farm -> Local:
```bash
scp -r username@farm.cse.ucdavis.edu:~/farmdata local-directory
```
- Resumable transfer:
```bash
rsync -aP -e ssh username@farm.cse.ucdavis.edu:~/farmdata ./
```

## Storage and Disk Usage

```bash
df -h ~
df -h /group/qtlchenggrp/
du -h --max-depth=1 /path/to/folder
```

## SLURM Utilities (Beyond Basics)

- Job detail:
```bash
scontrol show job <jobid>
```
- Weekly history (GNU date syntax):
```bash
sacct --format=user,account%15,jobid%15,nodelist%15,state%20,jobname%20,partition,Timelimit,start,elapsed,ReqNodes,AllocNodes,ReqCPUS,ReqMem,maxvmsize,MaxRSS --starttime=$(date --iso-8601 --date='1 week ago') -u <userid> | less
```
- Specific job history:
```bash
sacct --format=user,account%15,jobid%15,nodelist%15,state%20,jobname%20,partition,Timelimit,start,elapsed,ReqNodes,AllocNodes,ReqCPUS,ReqMem,maxvmsize,MaxRSS -j <jobid>
```

Interpretation notes:
- `MaxRSS`: peak physical RAM used.
- `MaxVMSize`: peak virtual memory size.

## Partition Families

- `high`, `med`, `low`: parallel/Infiniband nodes (`high` commonly used for MPI workloads).
- `bmh`, `bmm`, `bml`: large-memory node partitions.
- Confirm current policy/specs in FAQ before hardcoding partition choices.

## Important Caution

- Avoid running heavy work on the head node.
- Check head-node processes for your account:
```bash
htop -u <userid>
```
- Overloading the head node can trigger account lock and requires contact with HPC support.

## Permission Hygiene

- Directories only:
```bash
find /path/to/directory -type d -exec chmod 700 {} \;
```
- Files only:
```bash
find /path/to/directory -type f -exec chmod 600 {} \;
```
- Avoid blanket `chmod -R 700` when file/directory permission needs differ.
