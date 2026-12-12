#!/usr/bin/python

from datetime import datetime
import serial
import struct
import re
import time
import requests

url='http://varhost/varshare/varstore.php'
day_meter = 0

while True:
  c=0
  d=0

  ser = serial.Serial(
      port='/dev/ttyUSB0',
      baudrate=4800,
      parity=serial.PARITY_NONE,
      stopbits=serial.STOPBITS_ONE,
      bytesize=serial.EIGHTBITS
  )

  while (c < 15 ):
    s = ser.read(1).hex()

    if ( s == "24"):
      s = ser.read(3).hex()
      if ( s == "560021"):
        s = ser.read(1).hex()
        big_end = int(s, 16)
        s = ser.read(1).hex()
        small_end = int(s, 16)

        watts = (big_end * 256)+ small_end
        kwatts = watts/1000
        print ( small_end)
        print ( big_end)
        print (kwatts)
        day_meter = day_meter + (kwatts * (1/720))
        day_meter_round = day_meter
        day_meter_round = round(day_meter_round, 2)
        print (day_meter_round)
        print(c)


        nw = datetime.now()
        hrs = nw.hour;mins = nw.minute;
        if hrs == 0 and mins <= 1:
          day_meter_round = 0

        myobj = {'varname': 'elec_5sec' ,
                 'value': kwatts,
                 'action' : 'Send' }
        x = requests.post(url, data = myobj)

        if (d == 3):
          # only update this irregularly
          myobj = {'varname': 'day_meter' ,
                   'value': day_meter_round,
                   'action' : 'Send' }
          x = requests.post(url, data = myobj) 
          d=0
 
        d=d+1
        time.sleep(5)
    c=c+1

  ser.close()
