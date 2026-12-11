#!/bin/sh
# Filters pg_dump output on stdin: drops the per-run \restrict token and the
# version banners, so the local script and CI produce byte-identical files.
set -eu

sed -e '/^\\restrict /d' \
    -e '/^\\unrestrict /d' \
    -e '/^-- Dumped from database version /d' \
    -e '/^-- Dumped by pg_dump version /d'
