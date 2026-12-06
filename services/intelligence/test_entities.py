from clients.home_assistant import home_assistant_client

entities = home_assistant_client.get_states()

print(f"Discovered {len(entities)} entities\n")

for entity in entities:
    print(f"{entity['entity_id']}: {entity['state']}")