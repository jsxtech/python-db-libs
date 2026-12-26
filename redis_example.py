# python redis library example

# Import the Redis library
import redis
import os
from uuid import uuid4


def main():
    r = None

    try:

        # Create a Redis client object
        r = redis.Redis(
            host=os.environ.get('REDIS_HOST', 'localhost'),
            port=int(os.environ.get('REDIS_PORT', '6379')),
            db=int(os.environ.get('REDIS_DB', '0'))
        )

        # Give each run its own keys, even when multiple examples run at once.
        prefix = f"python-db-libs:{uuid4().hex}:"
        name_key, email_key = prefix + 'name', prefix + 'email'
        set_key, list_key, hash_key = prefix + 'set', prefix + 'list', prefix + 'hash'

        try:
            # Set a key-value pair
            r.set(name_key, 'Jaspal')
            r.set(email_key, 'jaspal@mail.com')

            # Retrieve the value of the key
            value = r.get(name_key)
            print(value)  # Output: b'Jaspal'

            # Add an item to a set
            r.sadd(set_key, 'Jaspal')
            r.sadd(set_key, 'jaspal@mail.com')

            # Retrieve the members of the set
            users_set = r.smembers(set_key)
            print(users_set)  # Output: {b'Jaspal', b'jaspal@mail.com'}

            # Create a list
            r.lpush(list_key, 'Jaspal')
            r.lpush(list_key, 'jaspal@mail.com')

            # Retrieve the list
            users_list = r.lrange(list_key, 0, -1)
            print(users_list)  # Output: [b'jaspal@mail.com', b'Jaspal']

            # Create a hash
            r.hset(hash_key, 'name', 'Jaspal')
            r.hset(hash_key, 'email', 'jaspal@mail.com')

            # Retrieve the hash
            users_hash = r.hgetall(hash_key)
            print(users_hash)  # Output: {b'name': b'Jaspal', b'email': b'jaspal@mail.com'}
        finally:
            r.delete(name_key, email_key, set_key, list_key, hash_key)

    finally:
        if r is not None:
            r.close()


if __name__ == "__main__":
    main()
