import json
import clickhouse_connect
from datetime import datetime, timedelta


utc = 8

class PyCH:
    def get_all_within_rad(radius):
        ret = -1     

        try:
            client = clickhouse_connect.get_client(
                host='43.216.120.113',
                user='default'
            )            
        except:
            return ret, None


        # query for the last 1 days for class B vessels
        result = client.query(
            f'''
                WITH datastatic AS (
                    SELECT mmsi, shipName, shipType, shipTypeDesc, vendor, model, serial, callsign, to_bow, to_stern, to_port, to_starboard,
                    row_number() OVER (PARTITION BY mmsi ORDER BY ts DESC) AS rowcountby_mmsi
                    FROM pnav.ais_type24
                    WHERE (ts >= date_add(MINUTE, -60, now()) and ts <= now())  
                        AND shipType<>0           
                ),
                datastatic2 AS (
                    SELECT mmsi, shipName,
                    row_number() OVER (PARTITION BY mmsi ORDER BY ts DESC) AS rowcountby_mmsi
                    FROM pnav.ais_type24
                    WHERE (ts >= date_add(MINUTE, -60, now()) and ts <= now())  
                        AND shipName<>''             
                ),  
                datastatic_fin AS (
                    SELECT * FROM datastatic WHERE rowcountby_mmsi = 1
                ), 
                datastatic2_fin AS (
                    SELECT * FROM datastatic2 WHERE rowcountby_mmsi = 1
                ),                               
                dataposition AS (
                    SELECT ts, mmsi, sog, cog, trueHeading, longitude, latitude,
                    row_number() OVER (PARTITION BY mmsi ORDER BY ts DESC) AS rowcountby_mmsi
                    FROM pnav.ais_type18
                    WHERE ts >= date_add(MINUTE, -60, now()) and ts <= now() 
                )
                SELECT dp.*, ds2.shipName, ds.shipType, ds.shipTypeDesc, ds.vendor, ds.model, ds.serial, ds.callsign, ds.to_bow, ds.to_stern, ds.to_port, ds.to_starboard
                FROM dataposition dp
                JOIN datastatic_fin ds on dp.mmsi=ds.mmsi
                JOIN datastatic2_fin ds2 on dp.mmsi=ds2.mmsi
                WHERE dp.rowcountby_mmsi = 1 
                AND geoDistance(longitude, latitude, 104.0496254, 1.4037063) / 1852 <= {radius}
                ORDER BY dp.mmsi  
            '''
        )

        ret_result = []

        for i in result.result_rows:
            data = {
                "ts": (i[0] + timedelta(hours=8)).strftime("%Y-%m-%d %H:%M:%S"),
                'mmsi': i[1],
                'sog': i[2],
                'cog': i[3],
                'trueHeading': i[4],
                'longitude': i[5],
                'latitude': i[6],
                'navStatus': 15,
                'navStatusDesc': 'Not Available',                
                'shipName': i[8].replace('@', ''),
                'shipType': i[9],
                'shipTypeDesc': i[10],
                'vendor': i[11],
                'model': i[12],
                'serial': i[13],
                'callsign': i[14].replace('@', ''),
                'to_bow': i[15],
                'to_stern': i[16],
                'to_port': i[17],
                'to_starboard': i[18],
                'class': 'B'
            }

            ret_result.append(data)


        # query for the last 1 minute for class A vessels
        result = client.query(
            f'''
                WITH datastatic AS (
                    SELECT mmsi, shipName, shipType, shipTypeDesc, '' AS vendor, '' AS model, '' AS serial, callsign, to_bow, to_stern, to_port, to_starboard,
                    row_number() OVER (PARTITION BY mmsi ORDER BY ts DESC) AS rowcountby_mmsi
                    FROM pnav.ais_static
                    WHERE (ts >= date_add(MINUTE, -30, now()) and ts <= now())  
                        AND NOT ISNULL(shipType)               
                ),
                datastatic2 AS (
                    SELECT mmsi, shipName,
                    row_number() OVER (PARTITION BY mmsi ORDER BY ts DESC) AS rowcountby_mmsi
                    FROM pnav.ais_static
                    WHERE (ts >= date_add(MINUTE, -30, now()) and ts <= now())  
                        AND shipName<>''           
                ),  
                datastatic_fin AS (
                    SELECT * FROM datastatic WHERE rowcountby_mmsi = 1
                ), 
                datastatic2_fin AS (
                    SELECT * FROM datastatic2 WHERE rowcountby_mmsi = 1
                ),                               
                dataposition AS (
                    SELECT ts, mmsi, sog, cog, trueHeading, longitude, latitude, navStatus, navStatusDesc,
                    row_number() OVER (PARTITION BY mmsi ORDER BY ts DESC) AS rowcountby_mmsi
                    FROM pnav.ais_position
                    WHERE ts >= date_add(MINUTE, -30, now()) and ts <= now()
                )
                SELECT dp.*, ds2.shipName, ds.shipType, ds.shipTypeDesc, ds.vendor, ds.model, ds.serial, ds.callsign, ds.to_bow, ds.to_stern, ds.to_port, ds.to_starboard
                FROM dataposition dp
                JOIN datastatic_fin ds on dp.mmsi=ds.mmsi
                JOIN datastatic2_fin ds2 on dp.mmsi=ds2.mmsi
                WHERE dp.rowcountby_mmsi = 1 
                AND geoDistance(longitude, latitude, 104.0496254, 1.4037063) / 1852 <= {radius}
                ORDER BY dp.mmsi  
            '''
        )

        for i in result.result_rows:
            data = {
                "ts": (i[0] + timedelta(hours=8)).strftime("%Y-%m-%d %H:%M:%S"),
                'mmsi': i[1],
                'sog': i[2],
                'cog': i[3],
                'trueHeading': i[4],
                'longitude': i[5],
                'latitude': i[6],
                'navStatus': i[7],
                'navStatusDesc': i[8],
                'shipName': i[10].replace('@', ''),
                'shipType': i[11],
                'shipTypeDesc': i[12],
                'vendor': i[13],
                'model': i[14],
                'serial': i[15],
                'callsign': i[16].replace('@', ''),
                'to_bow': i[17],
                'to_stern': i[18],
                'to_port': i[19],
                'to_starboard': i[20],
                'class': 'A'               
            }

            ret_result.append(data)

        # print(len(ret_result))
        return len(ret_result), ret_result  

