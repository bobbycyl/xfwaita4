#!/bin/bash
VALID_VARIANTS="dark light dark-hdpi light-hdpi dark-xhdpi light-xhdpi"

found=""
for v in ${VALID_VARIANTS}; do
    if [ -d "build/Xfwaita4-${v}" ]
    then
        found="${found} Xfwaita4-${v}"
    fi
done

if [ -z "${found}" ]
then
    echo "Error: no build files found"
    exit 1
fi

echo "Creating archive of all variants"
tar -zcf build/Xfwaita4.tar.gz -C build ${found}

for v in ${found}; do
    echo "Creating archive of ${v}"
    tar -zcf "build/${v}.tar.gz" -C build "${v}"
done
