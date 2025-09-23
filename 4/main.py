from server import OlympicsServer
from client import Client


def message_callback(topic, message):
    print(f"Received message on topic {topic}: {message}")


server = OlympicsServer()

client = Client(server)

client.subscribe("sports/", message_callback)

client.publish("sports/football", "Football match result: Team A won!", qos=1)
client.publish("sports/football/worldcup", "World Cup result: Team Z won!", qos=1)
client.publish("sports/basketball/nba", "NBA result: Team Y won!", qos=1)
