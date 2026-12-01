# Write your code here
import json
import re
from datetime import datetime

class EasyRiderDB():
    def __init__(self):
        self.database = []
        self.error_base = {'bus_id': {'type': int, 'errors': 0, 'required': True},
                           'stop_id': {'type': int, 'errors': 0, 'required': True},
                           'stop_name': {'type': str, 'errors': 0, 'required': True},
                           'next_stop': {'type': int, 'errors': 0, 'required': True},
                           'stop_type': {'type': chr, 'errors': 0, 'required': False},
                           'a_time': {'type': 'time', 'errors': 0, 'required': True}}
        self.lines_database = {}

    # export base to json
    def export_to_json(self, file_name):
        with open(file_name, 'w') as file:
            json.dump(self.database, file)

    def import_from_json(self, file_name):
        with open(file_name, 'r') as file:
            self.database = json.load(file)

    # import base input from raw input string
    def import_from_json_string(self, json_string):
        self.database = json.loads(json_string)

    # retrieve sth from base not developed yet
    def retrieve_database(self):
        return self.database

    # this method finds errors in the database and updates the error base
    def find_errors(self):
        # for every record of databes
        for entry in self.database:

            # listing the bus lines, counting the bus stops within the bus lines
            if entry['bus_id'] not in self.lines_database:
                self.lines_database[entry['bus_id']] = {'bus_stop_count':1, 'start_bus_stop_count':0, 'finish_bus_stop_count':0}
            else:
                self.lines_database[entry['bus_id']]['bus_stop_count'] += 1
            if entry['stop_type'] == 'S':
                self.lines_database[entry['bus_id']]['start_bus_stop_count'] += 1
            elif entry['stop_type'] == 'F':
                self.lines_database[entry['bus_id']]['finish_bus_stop_count'] += 1

            # print('entry', entry)
            # for every field in error base
            for key in ['bus_id','stop_id', 'stop_name', 'next_stop', 'stop_type', 'a_time']:
                # print('key', key)
                # check if empty fields are present in required fields
                if (key in ['bus_id','stop_id', 'stop_type', 'a_time']) and not entry[key] and self.error_base[key]['required']:
                    self.error_base[key]['errors'] += 1
                    # print('empty error')
                    continue

                if key == 'next_stop' and not entry[key] and not entry[key] == 0:
                    self.error_base[key]['errors'] += 1
                    # print('empty error')
                    continue

                # check if the type of field is correct
                if (key in ['bus_id','stop_id', 'stop_name', 'next_stop']) and (not type(entry[key]) is self.error_base[key]['type']):
                    self.error_base[key]['errors'] += 1
                    # print('type error')
                    continue

                # check if 'stop name' ends with one of the suffixes 'Road', 'Avenue', 'Boulevard', 'Street'
                if key == 'stop_name':

                    suffixes = ['Road', 'Avenue', 'Boulevard', 'Street']
                    suffix_check_list = [re.match(fr'^([A-Z][a-z]+ )+({suffix})$', entry['stop_name']) for suffix in suffixes]
                    # print(suffix_check_list)
                    if not any(suffix_check_list):
                        self.error_base[key]['errors'] += 1
                        # print('suffix error')
                        continue

                # check if the stop_type is one of the allowed values ['S', 'O', 'F', '']
                if key == 'stop_type' and (entry['stop_type'] not in ['S', 'O', 'F', '']):
                    self.error_base['stop_type']['errors'] += 1
                    # print('stop_type error')
                    continue

                # check if the time format is correct
                if key == 'a_time':
                    # print(entry[key])
                    if len(entry[key]) != 5 or '.' in entry[key]:
                        self.error_base['a_time']['errors'] += 1
                        # print('time format error')
                        continue
                    try:
                        datetime.strptime(entry['a_time'], '%H:%M')
                    except ValueError, TypeError:
                        # print('time format error')
                        self.error_base['a_time']['errors'] += 1
                        continue

        for line in self.lines_database.keys():
            line_entries = [x for x in self.database if x['bus_id'] == line]
            for index in range(len(line_entries) - 1):
                if datetime.strptime(line_entries[index]['a_time'], '%H:%M') >= datetime.strptime(line_entries[index + 1]['a_time'], '%H:%M'):
                    # print(line_entries[index], line_entries[index + 1])
                    # print('error')
                    self.error_base['a_time']['errors'] += 1
                    break








def main():
    easy_rider_db = EasyRiderDB()
    # easy_rider_db.import_from_json('input6.json')
    easy_rider_db.import_from_json_string(input())
    # print(*easy_rider_db.retrieve_database(), sep="\n")
    easy_rider_db.find_errors()

    # printing the number of errors
    print(f'Type and field validation: {sum([value["errors"] for value in easy_rider_db.error_base.values()])} errors')
    for key, value in easy_rider_db.error_base.items():
        print(key + ': ' + str(value['errors']))

    # printing the bus-stop count for all the lines
    print('\nLine names and number of stops:')
    for bus_id, value in easy_rider_db.lines_database.items():
        print(f'bus_id: {bus_id} stops: {value["bus_stop_count"]}')

    # printing the output of content validation
    content_valid = True
    for bus_id, value in easy_rider_db.lines_database.items():
        if value['start_bus_stop_count'] != 1 or value['finish_bus_stop_count'] != 1:
            print(f'There is no start or end stop for the line: {bus_id}')
            content_valid = False
            break

    # creating lists of start, finish and shared stops
    if content_valid:
        start_stops = []
        finish_stops = []
        shared_stops = []
        stops_checked = []
        for entry in easy_rider_db.database:
            if entry['stop_type'] == 'S':
                if entry['stop_name'] not in start_stops:
                    start_stops.append(entry['stop_name'])
            elif entry['stop_type'] == 'F':
                if entry['stop_name'] not in finish_stops:
                    finish_stops.append(entry['stop_name'])

            if entry['stop_name'] in stops_checked:
                if entry['stop_name'] not in shared_stops:
                    shared_stops.append(entry['stop_name'])
            else:
                stops_checked.append(entry['stop_name'])

        # printing the lists of start, finish and shared stops
        print(f'\nStart stops: {len(start_stops)} {sorted(start_stops)}')
        print(f'Transfer stops: {len(shared_stops)} {sorted(shared_stops)}')
        print(f'Finish stops: {len(finish_stops)} {sorted(finish_stops)}')
        on_demand_stops = list(set(stops_checked) - set(start_stops + shared_stops + finish_stops))
        print(f'On demand stops: {len(on_demand_stops)} {sorted(on_demand_stops)}')



if __name__ == '__main__':
    main()
