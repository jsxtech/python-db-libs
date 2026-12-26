# python mongo library example

# Import the PyMongo library
import pymongo
import os


def main():
    client = None

    try:

        # Create a client, database, and collection instances
        mongo_host = os.environ.get('MONGO_HOST', 'localhost')
        mongo_port = int(os.environ.get('MONGO_PORT', '27017'))
        # serverSelectionTimeoutMS keeps the example from blocking ~30s when no server is up.
        client = pymongo.MongoClient(mongo_host, mongo_port, serverSelectionTimeoutMS=2000)
        db = client['my_database']
        collection = db['my_collection']

        # Insert a document
        document = {'name': 'Jaspal', 'email': 'jaspal@mail.com'}
        result = collection.insert_one(document)

        query = {'_id': result.inserted_id}

        # Find the inserted document with a cursor
        find_all_result = collection.find(query)
        for doc in find_all_result:
            print(doc)

        # Find a document
        find_one_result = collection.find_one(query)
        print(find_one_result)

        # Update a document
        new_values = {'$set': {'email': 'jaspal_new@mail.com'}}
        update_result = collection.update_one(query, new_values)
        print(update_result)

        # Delete a document
        delete_result = collection.delete_one(query)
        print(delete_result)

    finally:
        # Close the connection
        if client is not None:
            client.close()


if __name__ == "__main__":
    main()
