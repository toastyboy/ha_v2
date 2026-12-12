#!/usr/bin/python
#sleep () quit() exit()

# updated Dec 2026 check for file inverter_stop.txt, this prevents the inverters from
# running when (for example) charging batteries at night

import serial
import struct
import re
import time
import requests
import os

url = "http://192.168.100.120/varshare/varshow.php?search=elec_5sec"
url2 = "http://192.168.100.120/varshare/varshow.php?search=batt_percentage"
target = 100  # ideal energy use in kw
demand = 200 # generation level initial value
n = 0 
file_path = "inverter_stop.txt"

ser = serial.Serial(
    port='/dev/ttyUSB1',
    baudrate=4800,
    parity=serial.PARITY_NONE,
    stopbits=serial.STOPBITS_ONE,
    bytesize=serial.EIGHTBITS
)

while True:
  while os.path.exists(file_path):
    time.sleep(5) # check every 5 secs

  if ( n > 15 ):
    n=0
    f = requests.get(url)
    page_data = str(f.content)
    print (page_data)
    fields=page_data.split("|")
    current=float(fields[2])
    current=int(current*1000)
    print ( current )

    g = requests.get(url2)
    page_data2 = str(g.content)
    fields2=page_data2.split("|")
    batt_perc=float(fields2[2])
 
    if ( current > target):
      demand = demand + 20  # old was demand + current - target
      if ( demand > 900 ):
        demand = 900

    if ( current < target):
      if ( demand > 0 ):
        demand = demand - 20 # old was demand - ( target - current )
    print ( demand )

#    demand = 500 # fudge

    if ( batt_perc > 90 ):
      demand = 900

#  f = open("inverterout.txt")
#  value=f.read()

  #demand=int(value)
  #watts=format(value, '#06x')
  #watts = re.sub(r'0x', '', watts)

  byte4 = int(demand/256); # (2 byte watts as short integer xaxb)
  if (byte4 < 0 or byte4 > 256):
      byte4 = 0

  byte5 = int(demand)-(byte4 * 256); # (2 byte watts as short integer xaxb)
  if (byte5 < 0 or byte5 > 256):
      byte5 = 0

  byte7 = (264 - byte4 - byte5); #checksum calculation
  if (byte7 > 256):
      byte7 = 8

  byte4 = format(byte4, '#04x')
  byte4 = re.sub(r'0x', '', byte4)
  byte4 = str(byte4)

  byte5 = format(byte5, '#04x')
  byte5 = re.sub(r'0x', '', byte5)
  byte5 = str(byte5)


  byte7 = format(byte7, '#04x')
  byte7 = re.sub(r'0x', '', byte7)
  byte7 = str(byte7)

  print ( byte4 + "  " + byte5 + "  " + byte7 )

  print(ser.isOpen())
  #thestring = bytes.fromhex("245600210366809F")
  #                           245600210320809F
  string = "24560021" + byte4 + byte5 + "80" + byte7
  string = str(string)
  print ( string )
  thestring = bytes.fromhex( string )
  data = thestring
  ser.write(data)
  #s = ser.read(1)
  #print(s)

  #data = str(data)
  print (  data )

  time.sleep(0.7)
  n=n+1

ser.close()
