FROM golang:1.27-alpine@sha256:70bd7ddea8b6cbe5d6943cde279d6b67feb10cc924fb9100d1d8757c1575b280 AS gosu
# Upstream 1.19 tag uses a non-SemVer name. Pin the corresponding commit.
RUN apk upgrade --no-cache \
    && CGO_ENABLED=0 GOTOOLCHAIN=local GOBIN=/out go install github.com/tianon/gosu@6456aaa0f3c854d199d0f037f068eb97515b7513

FROM mysql:8.4.13.1@sha256:32e5836cf9530d670b55a27114f647c7d6bca27efacb87b47f83b41e7362c378
RUN rpm -e mysql-shell \
    && microdnf upgrade -y \
    && microdnf clean all
COPY --from=gosu /out/gosu /usr/local/bin/gosu
RUN gosu mysql true
