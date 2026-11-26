#!/bin/bash
ROOTDIR="${HOME}/.themes"

VALID_VARIANTS="dark light dark-hdpi light-hdpi dark-xhdpi light-xhdpi"

for v in ${VALID_VARIANTS}; do
    target="${ROOTDIR}/Xfwaita4-${v}"
    if [ -d "${target}" ]
    then
        echo "Uninstalling Xfwaita4-${v}"
        rm -rf "${target}"
    fi
done
