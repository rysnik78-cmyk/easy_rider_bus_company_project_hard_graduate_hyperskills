# Write your code here
import json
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

    def export_to_json(self, file_name):
        with open(file_name, 'w') as file:
            json.dump(self.database, file)

    def import_from_json(self, file_name):
        with open(file_name, 'r') as file:
            self.database = json.load(file)

    def import_from_json_string(self, json_string):
        self.database = json.loads(json_string)

    def retrieve_database(self):
        return self.database

    def find_errors(self):
        for entry in self.database:
            # check if empty fields are present in required fields
            for key in ['bus_id','stop_id', 'stop_name']:
                if not entry[key] and self.error_base[key]['required']:
                    self.error_base[key]['errors'] += 1
                elif not type(entry[key]) is self.error_base[key]['type']:
                    self.error_base[key]['errors'] += 1

            if not type(entry['next_stop']) is int:
                self.error_base['next_stop']['errors'] += 1

            if entry['stop_type'] not in ['S', 'O', 'F', '']:
                self.error_base['stop_type']['errors'] += 1

            if not entry['a_time']:
                self.error_base['a_time']['errors'] += 1
            else:
                try:
                    datetime.strptime(entry['a_time'], '%H:%M')
                except ValueError, TypeError:
                    self.error_base['a_time']['errors'] += 1


def main():
    easy_rider_db = EasyRiderDB()
    # easy_rider_db.import_from_json('input.json')
    easy_rider_db.import_from_json_string(input())
    # print(*easy_rider_db.retrieve_database(), sep="\n")
    easy_rider_db.find_errors()
    print(f'Type and field validation: {sum([value["errors"] for value in easy_rider_db.error_base.values()])} errors')
    for key, value in easy_rider_db.error_base.items():
        print(key, value['errors'])


if __name__ == '__main__':
    main()
