from machine import Pin, ADC
import time


dpin = Pin(15, Pin.IN)
adc_pin = Pin(2)
adc = ADC(adc_pin)

colors_l=[]
colors={
}
print("STARTING")
time.sleep(3)
for x in range(0,3):
    values=[]
    for x in range(0,10):
        values.append(adc.read())
        print(values)
        time.sleep(0.6)
    med=sum(values)//len(values)
    colors_l.append(med)
    print(colors_l)
    time.sleep(3)
    
    
colors_l.sort()
colors["red"] = colors_l[0]
colors["green"] = colors_l[1]
colors["blue"] = colors_l[2]
print(colors_l, colors)