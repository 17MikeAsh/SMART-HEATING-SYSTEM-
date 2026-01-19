import tkinter as tk
import tkinter.ttk as ttk
from Ex02DesktopCodeIoT import SmartHeating

class HeaterApp:
    def __init__(self, parentWindow):
        self.sh = SmartHeating()  # IoT interface object
        # Ensure attributes exist
        if not hasattr(self.sh, "weekendMode"):
            self.sh.weekendMode = False
        if not hasattr(self.sh, "ecoMode"):
            self.sh.ecoMode = False

        self.window = parentWindow

        # Labels
        self.actualTempLabel = ttk.Label(self.window, text="Actual Temperature [C]:")
        self.boilerOnLabel = ttk.Label(self.window, text="Boiler State:")
        self.targetTempLabel = ttk.Label(self.window, text="Target Temperature [C]:")        
        self.actualTemp = ttk.Label(self.window)
        self.targetTemp = ttk.Entry(self.window)
        self.targetTemp.bind('<Key-Return>', self.targetCallback)
        self.boilerOn = ttk.Label(self.window)

        # Checkbuttons
        self.isEnabled = ttk.Checkbutton(self.window, text="Heating Enabled", command=self.enableCallback)
        self.weekendCheck = ttk.Checkbutton(self.window, text="Weekend Mode", command=self.weekendCallback)
        self.ecoCheck = ttk.Checkbutton(self.window, text="Eco Mode", command=self.ecoCallback)

        # Set defaults
        self.isEnabled.invoke()
        if self.sh.weekendMode:
            self.weekendCheck.invoke()
        if self.sh.ecoMode:
            self.ecoCheck.invoke()

        # Layout
        self.actualTempLabel.grid(column=0, row=0, sticky='e')
        self.actualTemp.grid(column=1, row=0, sticky='w')
        self.boilerOnLabel.grid(column=0, row=1, sticky='e')
        self.boilerOn.grid(column=1, row=1, sticky='w')
        self.targetTempLabel.grid(column=0, row=2, sticky='e')
        self.targetTemp.grid(column=1, row=2, sticky='w')
        self.isEnabled.grid(column=0, row=3)
        self.weekendCheck.grid(column=0, row=4)
        self.ecoCheck.grid(column=0, row=5)

        # Start timer
        self.window.after(2000, self.timerCallback)

    # Callbacks
    def enableCallback(self):
        self.sh.isHeatingEnabled = ('selected' in self.isEnabled.state())
        print("Heating Enabled:", self.sh.isHeatingEnabled)

    def weekendCallback(self):
        self.sh.weekendMode = ('selected' in self.weekendCheck.state())
        print("Weekend Mode:", self.sh.weekendMode)

    def ecoCallback(self):
        self.sh.ecoMode = ('selected' in self.ecoCheck.state())
        print("Eco Mode:", self.sh.ecoMode)

    def targetCallback(self, event):
        self.sh.targetTemperature = int(self.targetTemp.get())
        print("Target Temp:", self.sh.targetTemperature)

    # Timer updates
    def timerCallback(self):
        self.sh.postData()
        self.sh.updateFromIoT()
        self.boilerOn.config(text=str(self.sh.isBoilerOn))
        self.actualTemp.config(text=str(self.sh.actualTemperature))
        self.window.after(2000, self.timerCallback)


window = tk.Tk()
app = HeaterApp(window)
window.mainloop()
