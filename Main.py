from machine import Pin, Timer, ADC
import network, time, urequests, json
import mykeys  # Contains WiFi and ThingSpeak credentials

# Connect to WiFi
print("Connecting to WiFi...", end="")
wifi = network.WLAN(network.STA_IF)
wifi.active(True)
wifi.connect(mykeys.SSID, mykeys.KEY)
while not wifi.isconnected():
    print(".", end="")
    time.sleep(0.25)
print(" Connected")


# Smart Heater Class
class SmartHeaterPico:
    def __init__(self):
        # LEDs
        self.enabledLED = Pin('GP19', Pin.OUT)
        self.boilerLED  = Pin('GP18', Pin.OUT)

        # Sensors
        self.tempAdc = ADC('GP26')
        self.targetPot = ADC('GP27')
        self.weekendBTN = Pin('GP21', Pin.IN, Pin.PULL_UP)
        self.ecoBTN = Pin('GP20', Pin.IN, Pin.PULL_UP)

        # Control / state
        self.targetTemperature = 20
        self.isHeatingEnabled = True
        self.timeSinceLastPost = 1000
        self.lastID = 0
        self.uploadData = {'api_key': mykeys.WRITE_KEY}

        # New modes
        self.ecoMode = True
        self.weekendMode = False

        # Timer
        self.tmr = Timer(period=2000, callback=self.updateHeating)

    # Update heating logic
    def updateHeating(self, timer):
        # Read temperature
        currentTemp = int(self.tempAdc.read_u16() / 397)
        currentTemp = int(self.targetPot.read_u16() 

        # Weekend / Energy Saving Mode
        weekday = time.localtime()[6]  # 0=Mon, 6=Sun
        self.weekendMode = True if weekday >= 5 else False
        weekendAdjustment = -2 if self.weekendMode else 0

        
        # Night/Day Adjustment
        hour = time.localtime()[3]
        if 22 <= hour or hour < 6:
            nightDayAdjustment = -2
        elif 6 <= hour < 9 or 18 <= hour < 22:
            nightDayAdjustment = 2
        else:
            nightDayAdjustment = 0

        
        # Eco Mode Adjustment
        ecoAdjustment = -2 if self.ecoMode else 0

        # Calculate final target temperature
        adjustedTarget = self.targetTemperature + weekendAdjustment + nightDayAdjustment + ecoAdjustment

        # Heating control logic
        if currentTemp < adjustedTarget and self.isHeatingEnabled:
            isBoilerOn = True
        else:
            isBoilerOn = False

        # Update LEDs
        self.boilerLED.value(isBoilerOn)
        self.enabledLED.value(self.isHeatingEnabled)

        # Logging
        print(f"Current Temp: {currentTemp}°C | Target Temp: {adjustedTarget}°C | Boiler On: {isBoilerOn}")
        print(f"Adjustments -> Weekend: {weekendAdjustment}, Night/Day: {nightDayAdjustment}, Eco: {ecoAdjustment}")

    
        # ThingSpeak - read data
        try:
            response = urequests.get('https://api.thingspeak.com/channels/' +
                                    mykeys.CHANNEL_ID + '/feeds.json?api_key=' +
                                    mykeys.READ_KEY + '&minutes=2').json()
            for feed in response['feeds']:
                if feed['entry_id'] > self.lastID:
                    self.lastID = feed['entry_id']

                    # Existing fields
                    if feed['field1'] is not None:
                        self.isHeatingEnabled = (feed['field1'] == 'True')
                        self.enabledLED.value(self.isHeatingEnabled)
                    if feed['field4'] is not None:
                        self.targetTemperature = int(feed['field4'])

                    # Improved fields
                    if feed['field5'] is not None:
                        self.weekendMode = (feed['field5'] == 'True')
                    if feed['field6'] is not None:
                        self.ecoMode = (feed['field6'] == 'True')

        except:
            print("Error reading from ThingSpeak")

        # ThingSpeak - post data
        self.timeSinceLastPost += 2
        if self.timeSinceLastPost > 30:
            self.uploadData['field2'] = 'True' if isBoilerOn else 'False'  # Boiler status
            self.uploadData['field3'] = currentTemp                          # Actual temp
            self.uploadData['field5'] = 'True' if self.weekendMode else 'False'
            self.uploadData['field6'] = 'True' if self.ecoMode else 'False'

            try:
                response = urequests.post('https://api.thingspeak.com/update.json',
                            headers={'Content-Type': 'application/json'},
                            data=json.dumps(self.uploadData))
                if response.status_code == 200 and response.json() != 0:
                    print("Post operation successful")
                    self.timeSinceLastPost = 0
            except:
                print("Error posting to ThingSpeak")


sh = SmartHeaterPico()