#!/usr/bin/env python3
# -*- coding:utf-8 -*-

import os

if 'TANGO_HOST' not in os.environ:
    os.environ['TANGO_HOST'] = 'localhost:10000'
if 'TANGO_HOME' not in os.environ:
    os.environ['TANGO_HOME'] = '/usr/local/tango'

import argparse, textwrap, sys
from typing import *
from tango import *
from pathlib import Path
import json

_T = TypeVar('_T')
db = Database()

class listServersAction(argparse.Action):
    def __init__(self, option_strings: Sequence[str], dest: str, nargs: int | str | None = None, 
                 const: _T | None = None, default: _T | str | None = None, type: Callable[[str], _T] | argparse.FileType | None = None, 
                 choices: Iterable[_T] | None = None, required: bool = False, help: str | None = None, 
                 metavar: str | tuple[str, ...] | None = None) -> None:
        super().__init__(option_strings, dest, nargs, const, default, type, choices, required, help, metavar)
    def __call__(self, parser: argparse.ArgumentParser, namespace: argparse.Namespace, 
                 values: str | Sequence[Any] | None, option_string: str | None = None) -> None:
        namespace.print_details = values
        try:
            servers = db.get_server_list()
            out = ''
            for i in servers:
                out += f'\n  {i}'
                if namespace.print_details == 1:
                    dev_class_list = db.get_device_class_list(i)
                    for j in range(0,len(dev_class_list),2):
                        out += f'\n    - {dev_class_list[j]} [{dev_class_list[j+1]}]'
                out += '\n'
            print(out)
        except Exception as ex:
            raise ex
        return

class listDevicesAction(argparse.Action):
    def __init__(self, option_strings: Sequence[str], dest: str, nargs: int | str | None = None, 
                 const: _T | None = None, default: _T | str | None = None, type: Callable[[str], _T] | argparse.FileType | None = None, 
                 choices: Iterable[_T] | None = None, required: bool = False, help: str | None = None, 
                 metavar: str | tuple[str, ...] | None = None) -> None:
        super().__init__(option_strings, dest, nargs, const, default, type, choices, required, help, metavar)
    def __call__(self, parser: argparse.ArgumentParser, namespace: argparse.Namespace, 
                 values: str | Sequence[Any] | None, option_string: str | None = None) -> None:
        try:
            dev_class_list = db.get_device_class_list(values)
            out = f'\n  Server: {values}\n  Devices:'
            for i in range(0,len(dev_class_list),2):
                out += f'\n    - {dev_class_list[i]} [{dev_class_list[i+1]}]'
            out += '\n'
            print(out)
        except Exception as ex:
            raise ex
        return

class removeServerAction(argparse.Action):
    def __init__(self, option_strings: Sequence[str], dest: str, nargs: int | str | None = None, 
                 const: _T | None = None, default: _T | str | None = None, type: Callable[[str], _T] | argparse.FileType | None = None, 
                 choices: Iterable[_T] | None = None, required: bool = False, help: str | None = None, 
                 metavar: str | tuple[str, ...] | None = None) -> None:
        super().__init__(option_strings, dest, nargs, const, default, type, choices, required, help, metavar)
    def __call__(self, parser: argparse.ArgumentParser, namespace: argparse.Namespace, 
                 values: str | Sequence[Any] | None, option_string: str | None = None) -> None:
        try:
            db.delete_server(values)
        except Exception as ex:
            raise ex
        return

class removeDeviceAction(argparse.Action):
    def __init__(self, option_strings: Sequence[str], dest: str, nargs: int | str | None = None, 
                 const: _T | None = None, default: _T | str | None = None, type: Callable[[str], _T] | argparse.FileType | None = None, 
                 choices: Iterable[_T] | None = None, required: bool = False, help: str | None = None, 
                 metavar: str | tuple[str, ...] | None = None) -> None:
        super().__init__(option_strings, dest, nargs, const, default, type, choices, required, help, metavar)
    def __call__(self, parser: argparse.ArgumentParser, namespace: argparse.Namespace, 
                 values: str | Sequence[Any] | None, option_string: str | None = None) -> None:
        try:
            db.delete_device(values)
        except Exception as ex:
            raise ex
        return

class saveServerAction(argparse.Action):
    def __init__(self, option_strings: Sequence[str], dest: str, nargs: int | str | None = None, 
                 const: _T | None = None, default: _T | str | None = None, type: Callable[[str], _T] | argparse.FileType | None = None, 
                 choices: Iterable[_T] | None = None, required: bool = False, help: str | None = None, 
                 metavar: str | tuple[str, ...] | None = None) -> None:
        super().__init__(option_strings, dest, nargs, const, default, type, choices, required, help, metavar)
    def __call__(self, parser: argparse.ArgumentParser, namespace: argparse.Namespace, 
                 values: str | Sequence[Any] | None, option_string: str | None = None) -> None:
        dev_info = DbDevInfo()
        dev_info.server = values[0]
        dev_info.name = values[1]
        dev_info._class = values[2]
        try:
            db.add_server(dev_info.server, dev_info, with_dserver = True)
        except Exception as ex:
            raise ex
        return

class saveDeviceAction(argparse.Action):
    def __init__(self, option_strings: Sequence[str], dest: str, nargs: int | str | None = None, 
                 const: _T | None = None, default: _T | str | None = None, type: Callable[[str], _T] | argparse.FileType | None = None, 
                 choices: Iterable[_T] | None = None, required: bool = False, help: str | None = None, 
                 metavar: str | tuple[str, ...] | None = None) -> None:
        super().__init__(option_strings, dest, nargs, const, default, type, choices, required, help, metavar)
    def __call__(self, parser: argparse.ArgumentParser, namespace: argparse.Namespace, 
                 values: str | Sequence[Any] | None, option_string: str | None = None) -> None:
        dev_info = DbDevInfo()
        dev_info.server = values[0]
        dev_info.name = values[1]
        dev_info._class = values[2]
        try:
            db.add_device(dev_info)
        except Exception as ex:
            raise ex
        return

class listDevPropAction(argparse.Action):
    def __init__(self, option_strings: Sequence[str], dest: str, nargs: int | str | None = None, 
                 const: _T | None = None, default: _T | str | None = None, type: Callable[[str], _T] | argparse.FileType | None = None, 
                 choices: Iterable[_T] | None = None, required: bool = False, help: str | None = None, 
                 metavar: str | tuple[str, ...] | None = None) -> None:
        super().__init__(option_strings, dest, nargs, const, default, type, choices, required, help, metavar)
    def __call__(self, parser: argparse.ArgumentParser, namespace: argparse.Namespace, 
                 values: str | Sequence[Any] | None, option_string: str | None = None) -> None:
        devname = values[0]
        print_value = int(values[1])
        try:
            properties = db.get_device_property_list(devname,'*')
            mprop = 0
            for i in properties:
                if len(i)>mprop:
                    mprop = len(i)
            mprop += 2
            out = f'\n  Device:\n    {devname}\n\n  Properties:'
            for prop in properties:
                out += f'\n    - {prop}'
                if print_value == 1:
                    res = db.get_device_property(devname,prop)
                    out += ':'+' '.rjust(mprop-len(prop))+f'{res[prop]}'
            out += '\n'
            print(out)
        except Exception as ex:
            raise ex
        return

class getDevPropAction(argparse.Action):
    def __init__(self, option_strings: Sequence[str], dest: str, nargs: int | str | None = None, 
                 const: _T | None = None, default: _T | str | None = None, type: Callable[[str], _T] | argparse.FileType | None = None, 
                 choices: Iterable[_T] | None = None, required: bool = False, help: str | None = None, 
                 metavar: str | tuple[str, ...] | None = None) -> None:
        super().__init__(option_strings, dest, nargs, const, default, type, choices, required, help, metavar)
    def __call__(self, parser: argparse.ArgumentParser, namespace: argparse.Namespace, 
                 values: str | Sequence[Any] | None, option_string: str | None = None) -> None:
        devname = values[0]
        prop = values[1]
        try:
            val = db.get_device_property(devname,prop)
            out = f'\n  Device: {devname}\n  Property: {prop}\n  Value: {val}'
            print(out)
        except Exception as ex:
            raise ex
        return

class removeDevPropAction(argparse.Action):
    def __init__(self, option_strings: Sequence[str], dest: str, nargs: int | str | None = None, 
                 const: _T | None = None, default: _T | str | None = None, type: Callable[[str], _T] | argparse.FileType | None = None, 
                 choices: Iterable[_T] | None = None, required: bool = False, help: str | None = None, 
                 metavar: str | tuple[str, ...] | None = None) -> None:
        super().__init__(option_strings, dest, nargs, const, default, type, choices, required, help, metavar)
    def __call__(self, parser: argparse.ArgumentParser, namespace: argparse.Namespace, 
                 values: str | Sequence[Any] | None, option_string: str | None = None) -> None:
        devname = values[0]
        prop = values[1]
        try:
            db.delete_device_property(devname,prop)
        except Exception as ex:
            raise ex
        return

class saveDevPropAction(argparse.Action):
    def __init__(self, option_strings: Sequence[str], dest: str, nargs: int | str | None = None, 
                 const: _T | None = None, default: _T | str | None = None, type: Callable[[str], _T] | argparse.FileType | None = None, 
                 choices: Iterable[_T] | None = None, required: bool = False, help: str | None = None, 
                 metavar: str | tuple[str, ...] | None = None) -> None:
        super().__init__(option_strings, dest, nargs, const, default, type, choices, required, help, metavar)
    def __call__(self, parser: argparse.ArgumentParser, namespace: argparse.Namespace, 
                 values: str | Sequence[Any] | None, option_string: str | None = None) -> None:
        devname = values[0]
        prop = values[1]
        val = values[2]
        try:
            val = val.lstrip('[\'').rstrip('\']').split('\',\'')
            d = {}
            d[prop] = val
            db.put_device_property(devname,d)
        except Exception as ex:
            raise ex
        return

class listClassPropAction(argparse.Action):
    def __init__(self, option_strings: Sequence[str], dest: str, nargs: int | str | None = None, 
                 const: _T | None = None, default: _T | str | None = None, type: Callable[[str], _T] | argparse.FileType | None = None, 
                 choices: Iterable[_T] | None = None, required: bool = False, help: str | None = None, 
                 metavar: str | tuple[str, ...] | None = None) -> None:
        super().__init__(option_strings, dest, nargs, const, default, type, choices, required, help, metavar)
    def __call__(self, parser: argparse.ArgumentParser, namespace: argparse.Namespace, 
                 values: str | Sequence[Any] | None, option_string: str | None = None) -> None:
        classname = values[0]
        print_value = int(values[1])
        try:
            properties = db.get_class_property_list(classname)
            mprop = 0
            for i in properties:
                if len(i)>mprop:
                    mprop = len(i)
            mprop += 2
            out = f'\n  Class:\n    {classname}\n\n  Properties:'
            for prop in properties:
                out += f'\n    - {prop}'
                if print_value == 1:
                    res = db.get_class_property(classname,prop)
                    out += ':'+' '.rjust(mprop-len(prop))+f'{res[prop]}'
            out += '\n'
            print(out)
        except Exception as ex:
            raise ex
        return

class getClassPropAction(argparse.Action):
    def __init__(self, option_strings: Sequence[str], dest: str, nargs: int | str | None = None, 
                 const: _T | None = None, default: _T | str | None = None, type: Callable[[str], _T] | argparse.FileType | None = None, 
                 choices: Iterable[_T] | None = None, required: bool = False, help: str | None = None, 
                 metavar: str | tuple[str, ...] | None = None) -> None:
        super().__init__(option_strings, dest, nargs, const, default, type, choices, required, help, metavar)
    def __call__(self, parser: argparse.ArgumentParser, namespace: argparse.Namespace, 
                 values: str | Sequence[Any] | None, option_string: str | None = None) -> None:
        classname = values[0]
        prop = values[1]
        try:
            val = db.get_class_property(classname,prop)
            out = f'\n  Class: {classname}\n  Property: {prop}\n  Value: {val}'
            print(out)
        except Exception as ex:
            raise ex
        return

class removeClassPropAction(argparse.Action):
    def __init__(self, option_strings: Sequence[str], dest: str, nargs: int | str | None = None, 
                 const: _T | None = None, default: _T | str | None = None, type: Callable[[str], _T] | argparse.FileType | None = None, 
                 choices: Iterable[_T] | None = None, required: bool = False, help: str | None = None, 
                 metavar: str | tuple[str, ...] | None = None) -> None:
        super().__init__(option_strings, dest, nargs, const, default, type, choices, required, help, metavar)
    def __call__(self, parser: argparse.ArgumentParser, namespace: argparse.Namespace, 
                 values: str | Sequence[Any] | None, option_string: str | None = None) -> None:
        classname = values[0]
        prop = values[1]
        try:
            db.delete_class_property(classname,prop)
        except Exception as ex:
            raise ex
        return

class saveClassPropAction(argparse.Action):
    def __init__(self, option_strings: Sequence[str], dest: str, nargs: int | str | None = None, 
                 const: _T | None = None, default: _T | str | None = None, type: Callable[[str], _T] | argparse.FileType | None = None, 
                 choices: Iterable[_T] | None = None, required: bool = False, help: str | None = None, 
                 metavar: str | tuple[str, ...] | None = None) -> None:
        super().__init__(option_strings, dest, nargs, const, default, type, choices, required, help, metavar)
    def __call__(self, parser: argparse.ArgumentParser, namespace: argparse.Namespace, 
                 values: str | Sequence[Any] | None, option_string: str | None = None) -> None:
        classname = values[0]
        prop = values[1]
        val = values[2]
        try:
            val = val.lstrip('[\'').rstrip('\']').split('\',\'')
            d = {}
            d[prop] = val
            db.put_class_property(classname,d)
        except Exception as ex:
            raise ex
        return

class saveConfigurationFile(argparse.Action):
    def __init__(self, option_strings: Sequence[str], dest: str, nargs: int | str | None = None, 
                 const: _T | None = None, default: _T | str | None = None, type: Callable[[str], _T] | argparse.FileType | None = None, 
                 choices: Iterable[_T] | None = None, required: bool = False, help: str | None = None, 
                 metavar: str | tuple[str, ...] | None = None) -> None:
        super().__init__(option_strings, dest, nargs, const, default, type, choices, required, help, metavar)
    def __call__(self, parser: argparse.ArgumentParser, namespace: argparse.Namespace, 
                 values: str | Sequence[Any] | None, option_string: str | None = None) -> None:
        file_path = Path(values)
        if file_path.suffix == '.json':
            f = json.load(open(file_path))
            for el in f:
                if 'server' in el:
                    for inst in el['server']['istances']:
                        for dev in inst['devices']:
                            dev_info = DbDevInfo()
                            dev_info.server = f"{el['server']['name']}/{inst['name']}"
                            dev_info.name = dev['name']
                            dev_info._class = inst['class']
                            print()
                            print(f"Working on server {el['server']['name']}/{inst['name']}")
                            db.add_server(dev_info.server, dev_info, with_dserver = True)
                            db.put_device_property(dev['name'],dev['properties'])
            for el in f:
                if 'class' in el:
                    print()
                    print(f"Working on class {el['class']['name']}")
                    db.put_class_property(el['class']['name'],el['class']['properties'])

def main():
    parser = argparse.ArgumentParser(prog='jclip',
                                    formatter_class=argparse.RawDescriptionHelpFormatter,
                                    description='JCLIP - Tango Jive Command LIne in Python',
                                    epilog=textwrap.dedent('''\
                                                            Arguments:
                                                                file -> absolute path of the configuration file
                                                                server -> server name in server/instance form
                                                                device -> device name in xxx/yyy/zzz form
                                                                class -> class name
                                                                property -> property name
                                                                print_details -> print server details
                                                                    0 -> do not print server details
                                                                    1 -> print server details
                                                                print_value -> print property value
                                                                    0 -> do not print property value
                                                                    1 -> print property value
                                                                values -> property values, enclosed in square brackets
                                                            '''),
                                    conflict_handler='resolve')
    
    parser.add_argument('--file',
                        type=str,
                        help='Insert server and device configurations from json file',
                        metavar='[FILE]',
                        dest='file_path_string',
                        action=saveConfigurationFile)

    sand = parser.add_argument_group('Server and Devices',
                                     description='List, add and remove servers and devices', 
                                     conflict_handler='resolve')
    
    sand.add_argument('--list_servers', 
                      type=int, 
                      choices=[0,1], 
                      help='print servers list', 
                      metavar='[PRINT_DETAILS]', 
                      dest='print_details', 
                      action=listServersAction)
    
    sand.add_argument('--list_devices', 
                      type=str, 
                      help='print devices list for a specified server_name', 
                      metavar='[SERVER]', 
                      dest='server_name', 
                      action=listDevicesAction)
    
    sand.add_argument('--rm_server', 
                      type=str, 
                      help='delete specified server', 
                      metavar='[SERVER]', 
                      dest='server_name', 
                      action=removeServerAction)
    
    sand.add_argument('--rm_device', 
                      type=str, 
                      help='delete specified device', 
                      metavar='[DEVICE]', 
                      dest='device_name', 
                      action=removeDeviceAction)
    
    sand.add_argument('--save_server', 
                      nargs=3, 
                      type=str, 
                      help='save new server', 
                      metavar=('[SERVER]', '[DEVICE]', '[CLASS]'), 
                      dest='new_server', 
                      action=saveServerAction)
    
    sand.add_argument('--save_device', 
                      nargs=3, 
                      type=str, 
                      help='save new device', 
                      metavar=('[SERVER]', '[DEVICE]', '[CLASS]'), 
                      dest='new_device', 
                      action=saveDeviceAction)
    

    devprop = parser.add_argument_group('Device properties', 
                                        description='List, add and remove device properties', 
                                        conflict_handler='resolve')
    
    devprop.add_argument('--list_dev_prop', 
                         nargs=2, 
                         help='print device properties list for a specified device', 
                         metavar=('[DEVICE]','[PRINT_VALUE]'), 
                         action=listDevPropAction)
    
    devprop.add_argument('--get_dev_prop', 
                         nargs=2, 
                         help='print specified device property value', 
                         metavar=('[DEVICE]','[PROPERTY]'), 
                         action=getDevPropAction)
    
    devprop.add_argument('--rm_dev_prop', 
                         nargs=2, 
                         help='remove specified device property', 
                         metavar=('[DEVICE]','[PROPERTY]'), 
                         action=removeDevPropAction)
    
    devprop.add_argument('--save_dev_prop', 
                         nargs=3, 
                         help='save property value for a specified device', 
                         metavar=('[DEVICE]','[PROPERTY]','[VALUE]'), 
                         action=saveDevPropAction)
    
    
    classprop = parser.add_argument_group('Class properties', 
                                          description='List, add and remove class properties', 
                                          conflict_handler='resolve')
    
    classprop.add_argument('--list_class_prop', 
                           nargs=2, 
                           help='print class properties list for a specified class', 
                           metavar=('[CLASS]','[PRINT_VALUE]'), 
                           action=listClassPropAction)
    
    classprop.add_argument('--get_class_prop', 
                           nargs=2, 
                           help='print specified class property value', 
                           metavar=('[CLASS]','[PROPERTY]'), 
                           action=getClassPropAction)
    
    classprop.add_argument('--rm_class_prop', 
                           nargs=2, 
                           help='remove specified class property', 
                           metavar=('[CLASS]','[PROPERTY]'), 
                           action=removeClassPropAction)
    
    classprop.add_argument('--save_class_prop', 
                           nargs=3, 
                           help='save property value for a specified class', 
                           metavar=('[CLASS]','[PROPERTY]','[VALUE]'), 
                           action=saveClassPropAction)
    
    if len(sys.argv) >1:
        parser.parse_args(sys.argv[1:])
    else:
        parser.print_help()

if __name__ == '__main__':
    main()