import requests, json, datetime
import mykeys

class SmartHeating:
    def __init__(self):
        self.actualTemperature = 20  
        self.targetTemperature = 20
        self.isHeatingEnabled = True
        self.isBoilerOn = False
        self.weekendMode = False        
        self.ecoMode = True           
        self.lastID = 0
        self.uploadData = {'api_key': mykeys.WRITE_KEY}
        self.timeOfLastPost = datetime.datetime(1970,1,1)  

    def updateFromIoT(self):
        try:
            response = requests.get(
                f'https://api.thingspeak.com/channels/{mykeys.CHANNEL_ID}/feeds.json?api_key={mykeys.READ_KEY}&minutes=2'
            ).json()
        except Exception as e:
            print("Error connecting to ThingSpeak:", e)
            return

        print(f"{len(response['feeds'])} received.")
        for feed in response['feeds']:
            if feed['entry_id'] > self.lastID:
                self.lastID = feed['entry_id']

                # Update states safely
                self.isBoilerOn = feed.get('field2') == 'True' if feed.get('field2') else self.isBoilerOn
                self.actualTemperature = int(feed.get('field3')) if feed.get('field3') else self.actualTemperature
                self.weekendMode = feed.get('field5') == 'True' if feed.get('field5') else self.weekendMode
                self.ecoMode = feed.get('field6') == 'True' if feed.get('field6') else self.ecoMode

                print(f"Boiler: {self.isBoilerOn}, Temp: {self.actualTemperature}, Weekend: {self.weekendMode}, Eco: {self.ecoMode}")

    def postData(self):
        if (datetime.datetime.now() - self.timeOfLastPost).total_seconds() < 30:
            return False  # Limit post frequency

        self.uploadData['field1'] = 'True' if self.isHeatingEnabled else 'False'
        self.uploadData['field4'] = str(self.targetTemperature)
        self.uploadData['field5'] = 'True' if self.weekendMode else 'False'
        self.uploadData['field6'] = 'True' if self.ecoMode else 'False'

        try:
            response = requests.post(
                'https://api.thingspeak.com/update.json',
                headers={'Content-Type': 'application/json'},
                data=json.dumps(self.uploadData)
            )
            if response.status_code == 200 and response.json() != 0:
                print("Post operation successful")
                self.timeOfLastPost = datetime.datetime.now()
                return True
        except Exception as e:
            print("Error posting to ThingSpeak:", e)

        return False
