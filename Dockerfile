FROM gcc:14.2 AS build

WORKDIR /app
COPY parking.c .

# Compile static binary
RUN gcc -static -o parking parking.c

FROM scratch
ARG VERSION=1.0
LABEL version="${VERSION}"
COPY --from=build /app/parking /parking

# Secure non-root runtime environment
USER 65534:65534

ENTRYPOINT ["/parking"]
