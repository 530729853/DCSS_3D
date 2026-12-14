#!/bin/sh
set -eu
cd "$(dirname "$0")"
if [ "$(uname -sm)" != 'Linux x86_64' ]; then
    echo '此版本需要 x86_64 Linux。' >&2
    exit 1
fi
if [ ! -f linux/runtime/.ready-10 ]; then
    (
        flock -x 9
        if [ ! -f linux/runtime/.ready-10 ]; then
            echo '首次启动，正在解压 Linux 运行环境…'
            echo '13c4784bfc3bd4028467945eca65a0d52f0777208e1bcea264bd82a36ee51bee  linux/runtime.tar.gz' | sha256sum -c -
            tar -xzf linux/runtime.tar.gz -C linux
            touch linux/runtime/.ready-10
        fi
    ) 9>linux/.setup.lock
fi
if [ "$#" -eq 0 ]; then set -- --new; fi
if [ "$1" = --estate ]; then shift; fi
export OPENBLAS_NUM_THREADS=1
exec linux/runtime/python/bin/python3 -IBX utf8 app/linux_start.py "$@"
