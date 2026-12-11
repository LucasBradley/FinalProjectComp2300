# Testing SecureDrop with Docker

Runs two users, Alice and Bob, in separate containers on one network.

## Before you start

Open Docker Desktop and wait for the engine to start (`docker info` should show no errors).

Create the test network (only once):

```bash
docker network create sdnet
```

## Start the containers

Open two terminals and `cd` into the project folder in both.

Terminal 1:

```bash
docker run -it --rm --name alice --network sdnet -v "$PWD":/src:ro python:3.12-slim bash
```

Terminal 2:

```bash
docker run -it --rm --name bob --network sdnet -v "$PWD":/src:ro python:3.12-slim bash
```

## Inside each container

```bash
cp -r /src /app && cd /app && rm -rf data
pip install cryptography
python secure_drop.py    # register (answer y)
python secure_drop.py    # log in
```

Use `alice@gmail.com` in one and `bob@gmail.com` in the other. Passwords need at least 8 characters.

## Test contact listing

Menu: `1` adds a contact, `2` lists online contacts, `3` exits.

| Step | Who   | Action           | Expected          |
|------|-------|------------------|-------------------|
| 1    | Alice | Add Bob, then `2` | No friends online |
| 2    | Bob   | Add Alice, then `2` | Alice is listed |
| 3    | Alice | `2`              | Bob is listed     |
| 4    | Bob   | `3`              | Bob exits         |
| 5    | Alice | `2`              | No friends online |

## Notes

- Leaving a container deletes its test user and contacts.
- After changing code, exit both containers and start them again.
- `Name already in use`: run `docker rm -f alice bob`.