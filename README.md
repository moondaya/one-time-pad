# Security Lab 2 – One-time pad

Laboratory work No. 2 for the course *Security of Distributed Information Systems* (Lviv Polytechnic National University, group ITM-11).
A small Python program that encrypts and decrypts any file with a one-time pad.

> This is a learning project. Do not use it to protect important data.

## How it works

The key is as long as the file. Each byte of the message is combined with one byte of the key using XOR, and the same step with the same key brings the message back:

```
Encrypt   C = M xor K
Decrypt   M = C xor K

M   0100 1000   (letter H)
K   1011 0110
C   1111 1110
```

A one-time pad cannot be broken, but only if the key is:

1. **truly random**
2. **at least as long as the message**
3. **secret**
4. **never used twice**

## Running

Python 3 is enough. There is nothing to install.

**With file windows:**

```bash
python one_time_pad.py
```

**From the command line:**

```bash
python one_time_pad.py encrypt message.txt
python one_time_pad.py decrypt message.txt.otp --key-file message.txt.key
```

| File | Meaning |
|---|---|
| `message.txt.otp` | the encrypted file |
| `message.txt.key` | the key; keep it secret, because without it the message is lost |
| `message_decrypted.txt` | the message after decryption |

The program never replaces an existing file, so an old key cannot be lost by accident.

**Three kinds of keys:**

| Option | Key | Safe? |
|---|---|---|
| *(default)* | new random key from the operating system | yes, if used once |
| `--key-file pad.key` | your own key file | only if it is random and not used before |
| `--seed demo` | made from a word or number, the same every time | **no**, the word can be guessed |

**Try the example:**

```bash
python one_time_pad.py decrypt examples/sample.txt.otp --key-file examples/sample.txt.key
```

**Tests:**

```bash
python -m unittest -v
```

## Files

| File | Content |
|---|---|
| `one_time_pad.py` | the cipher, the menu with file windows and the command line |
| `test_one_time_pad.py` | 9 tests, including one that shows why a key must not be used twice |
| `examples/` | a sample text, its encrypted version and its key |

## Changes since the first version

The first commit holds the original lab program. The current version:

- **makes random keys by default.** Before, new keys always came from a seed, which can be guessed
- **decrypts files on their own.** Before, decrypting meant "encrypting" the encrypted file again
- **never overwrites a key.** Before, a second run on the same file replaced the old key
- adds tests, an example and a command line

Files made with the first version can still be decrypted with their key file.

## References

- Bellovin S. M. (2011). *Frank Miller: Inventor of the One-Time Pad.* Cryptologia.
- Rubin F. (1996). *One-Time Pad Cryptography.* Cryptologia, 20(4), 359–364.
- Rivest R. (2014). *Lecture notes 6.857.* MIT.

## Author

Aihiun Ateshohlu, group ITM-11, Lviv Polytechnic National University, 2026.

AI tools were used to improve the code after the first version and to write the tests, the sample text and this README.
