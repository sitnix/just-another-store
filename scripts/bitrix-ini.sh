#!/bin/bash

docker compose exec --user=bitrix php sh -c \
    'cd /opt/www/ && wget https://www.1c-bitrix.ru/download/scripts/bitrixsetup.php'
