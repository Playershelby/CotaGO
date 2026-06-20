import requests

response = requests.post(
    'https://app.apidevoos.dev/api/v1/flights/search',
    headers={
        'Authorization': 'mbx_live_e049052bc13e0f7090bae0f6eb69e40ee9675ca5fccfd0dccc3eecf82792b593',
        'Content-Type': 'application/json'
    },
    json={
        'type': 'round_trip',
        'slices': [
            {'origin': 'GRU', 'destination': 'MIA', 'departureDate': '2026-03-15'},
            {'origin': 'MIA', 'destination': 'GRU', 'departureDate': '2026-03-22'}
        ],
        'passengers': [
            {'type': 'adult', 'count': 2}
        ],
        'cabinClass': 'economy'
    }
)

data = response.json()
print(f"Request ID: {data['requestId']}")