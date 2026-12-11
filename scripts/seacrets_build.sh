#!/bin/bash

MYSQL_PASSWORD=$(openssl rand -hex 24)
POSTGRES_PASSWORD=$(openssl rand -hex 24)
PUSH_KEY=$(openssl rand -hex 64)

sed -i "s/CHANGE_MYSQL_ROOT_PASSWORD_HERE/${MYSQL_PASSWORD}/g" .env_mysql

sed -i "s/CHANGE_POSTGRESQL_POSTGRES_PASSWORD_HERE/${POSTGRES_PASSWORD}/g" .env_postgresql

sed -i "s/CHANGE_SECURITY_KEY_HERE/${PUSH_KEY}/g" .env_push

chmod 600 .env_mysql .env_postgresql .env_push
