CC      ?= cc
CFLAGS  ?= -Wall -Wextra -O2
BIN     := clite-runtime
SRC     := src/main.c

.PHONY: all clean

all: $(BIN)

$(BIN): $(SRC)
	$(CC) $(CFLAGS) -o $@ $(SRC)

clean:
	rm -f $(BIN)
