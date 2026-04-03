
from pymongo.mongo_client import MongoClient
from pymongo.server_api import ServerApi



URI = "mongodb+srv://seanperks:mTKSG2jXU1L0KSqu@moss.iijuzce.mongodb.net/?retryWrites=true&w=majority&appName=moss"


def connect():
    # Create a new client and connect to the server
    client = MongoClient(URI, server_api=ServerApi('1'))
    return client


def ping(client):
    # Send a ping to confirm a successful connection
    try:
        client.admin.command('ping')
        print("You successfully connected to MongoDB!")
    except Exception as e:
        print(e)

def connect_and_test():
    client = connect()
    ping(client)
    return client

if __name__ == "__main__":
    connect_and_test()