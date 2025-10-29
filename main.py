from motors import motor, omnidirecional
from machine import Pin, ADC
import time, bluetooth
from blue_uart import BLEUART
m3=motor(16,4,0)
m4=motor(5,17,2)

m1=motor(33,25,12)
m2=motor(27,26,14)

ble = bluetooth.BLE()
uart = BLEUART(ble, name="OmniBot")
omni=omnidirecional(m1,m2,m3,m4)


colors_dif_calibragem=165
mid_cube, down_cube, up_cube=None, None, None

def ler_cubos():
    adc_pinU=Pin(35)
    adc_pinD=Pin(34)
    adcD=ADC(adc_pinD)
    adcU=ADC(adc_pinU)
    pins=[adcD, adcU]

    colors_l=[]
    colors={
    }
    
    print("----STARTING----")
    time.sleep(3)
    
    for pin in range(0,1):
        values=[]
        for x in range(0,10):
            values.append(pins[pin].read())
            print(values)
            time.sleep(0.6)
        med=sum(values)//len(values)
        colors_l.append(med)
        colors[f"{pin}"]=med
        print(colors_l)
        time.sleep(3)

    #vermelho= +claro
    #verde= meio
    #azul= +escuro
    colors_l.sort()
    colors_dif=colors_l[1]-colors_l[0] 

    if colors_dif >= colors_dif_calibragem:
        for k,v in colors.items():
            if v == colors_l[1]:
                if k == "0":#baixo
                    cor_baixo="red"
                elif k == "1": #cima
                    cor_cima="red"
            if v == colors_l[0]:
                if k == "0":
                    cor_baixo="blue"
                elif k == "1":
                    cor_cima="blue"
        cor_faltante="green"

    else:
        cor_cima="green"
        cor_baixo="green"
        cor_faltante="blue"
        
    print(cor_cima, cor_baixo, cor_faltante)
    return cor_cima, cor_baixo, cor_faltante
    
def joystick_to_wheels(lx, ly, yaw, deadzone=0.2, trans_scale=0.8, rot_scale=0.25):
    if abs(lx) < deadzone: lx = 0
    if abs(ly) < deadzone: ly = 0
    if abs(yaw) < deadzone: yaw = 0
    lx *= trans_scale
    ly *= trans_scale
    yaw *= rot_scale

    v_fl = ly + lx + yaw  
    v_fr = ly - lx - yaw  
    v_bl = ly - lx + yaw
    v_br = ly + lx - yaw

    max_val = max(abs(v_fl), abs(v_fr), abs(v_bl), abs(v_br), 1.0)
    v_fl /= max_val
    v_fr /= max_val
    v_bl /= max_val
    v_br /= max_val

    return v_fl, v_fr, v_bl, v_br

def parse_xy(xy):
    parts = xy.split(",")
    x_raw = int(''.join(filter(str.isdigit, parts[0])))
    y_raw = int(''.join(filter(str.isdigit, parts[1])))
    return x_raw, y_raw

def on_command(data):
    
    text = data.decode().strip()
    print("Raw data:", text)
    if text[1] == "d":
        x_raw = 512
        y_raw = 512
        yaw_raw = 512

        if text[2] == "0":
            xy = text[2:].strip()
            x_raw, y_raw = parse_xy(xy)
            if x_raw is None or y_raw is None:
                print("Erro ao parsear joystick 1:", xy)
                return

        elif text[2] == "1":
            xy = text[2:].strip()
            _, yaw_raw = parse_xy(xy)  # ignora primeiro valor, pega yaw
            if yaw_raw is None:
                print("Erro ao parsear joystick 2:", xy)
                return

        # Normaliza 0-1024 -> -1..1
        lx = (x_raw - 512) / 512
        ly = (y_raw - 512) / 512
        yaw = (yaw_raw - 512) / 512

        v_fl, v_fr, v_bl, v_br = joystick_to_wheels(lx, ly, yaw)

        print("Velocidades omni:", v_fl, v_fr, v_bl, v_br)
        omni.move(v_fl, v_fr, v_br, v_bl)
    
    elif text[1] == 'b':
        omni.speed(0.45)
        if text[2] == "0": #frutas
            print("FRUTAS AUTONOMO")
            omni.forward()
            #omni.move(0.5, 0.4, 0.4, 0.5)
            time.sleep(5)
            omni.stop()
            time.sleep(0.5)
            omni.backward()
            time.sleep(0.8)
            omni.stop() #pega a prinera filera 
            print("pega a primera filera")
            omni.axis_forward.right()
            time.sleep(1)
            omni.stop()
            omni.backward()
            time.sleep(2.5)
            omni.stop()
            omni.sideway_right() # encosta na segunda fileira
            print("encosta na segunda fileira")
            time.sleep(1)
            omni.forward()
            time.sleep(2)
            omni.sideway_left() # volta 
            print("volta")

            
        elif text[2] == "1": # tampas
            pass
        elif text[2] == "2": # ler cubos
            omni.forward()
            time.sleep(3.5)
            omni.sideway_right()
            time.sleep(2)
            omni.stop()
            mid_cube, down_cube, up_cube=ler_cubos()
            
            time.sleep(1)
            omni.sideway_right
            time.sleep(2)
            omni.forward()
            
        elif text[2] == "3": # deixar bolas
            omni.sideway_left()
            time.sleep(2)
            omni.forward
            time.sleep(2.4)
            omni.stop()
            #ABRE O DROPPER
            omni.backward()
            time.sleep(2.4)
            omni.sideway_right()
            
        elif text[2] == "4": # vai e volta
            omni.forward()
            time.sleep(2)
            omni.stop()
            time.sleep(0.6)
            omni.backward()
            time.sleep(2)
            omni.stop()
        
uart.on_rx = on_command
print("BLE LIGADO")


