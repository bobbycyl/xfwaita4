#!/bin/bash
ROOTDIR="${HOME}/.themes"

VALID_VARIANTS="dark light dark-hdpi light-hdpi dark-xhdpi light-xhdpi"

main() {
    if [ $# -eq 0 ]
    then
        echo "Installing all variants"
        for v in ${VALID_VARIANTS}; do
            install_variant "${v}"
        done
    else
        for v in "$@"; do
            install_variant "${v}"
        done
    fi
}

install_variant() {
    case "$1" in
        dark|light|dark-hdpi|light-hdpi|dark-xhdpi|light-xhdpi)
            ;;
        *)
            echo "Error: invalid variant: $1"
            echo "Valid variants are: ${VALID_VARIANTS}"
            return 1
            ;;
    esac

    THEME_NAME="Xfwaita4-$1"
    BUILD_PATH="build/${THEME_NAME}"

    if [ ! -d "${BUILD_PATH}" ]
    then
        echo "Error: ${BUILD_PATH} is missing. Run ./build.sh $1 first."
        return 1
    fi

    echo "Installing ${THEME_NAME}"
    if [ -d "${ROOTDIR}/${THEME_NAME}" ]; then rm -rf "${ROOTDIR}/${THEME_NAME}"; fi;
    if [ ! -d "${ROOTDIR}" ]; then mkdir -p "${ROOTDIR}"; fi;
    cp -r "${BUILD_PATH}" "${ROOTDIR}"
}

main "$@"
