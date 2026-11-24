FROM gcc:latest
WORKDIR /app
COPY parking.c .
RUN gcc -o parking parking.c
ENTRYPOINT ["./parking"]