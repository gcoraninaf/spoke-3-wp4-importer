#!/usr/bin/env python3
# -*- coding:utf-8 -*-

import os

if 'TANGO_HOST' not in os.environ:
    os.environ['TANGO_HOST'] = 'localhost:10000'
if 'TANGO_HOME' not in os.environ:
    os.environ['TANGO_HOME'] = '/usr/local/tango'

import argparse, textwrap, sys, tango
from typing import *
from tango import *
import tango.exception
from tango.server import *

_T = TypeVar('_T')
# db = Database()
# dv = Device()
# dp = DeviceProxy('')

class getStateAction(argparse.Action):
    def __init__(self, option_strings: Sequence[str], dest: str, nargs: int | str | None = None, 
                 const: _T | None = None, default: _T | str | None = None, type: Callable[[str], _T] | argparse.FileType | None = None, 
                 choices: Iterable[_T] | None = None, required: bool = False, help: str | None = None, 
                 metavar: str | tuple[str, ...] | None = None) -> None:
        super().__init__(option_strings, dest, nargs, const, default, type, choices, required, help, metavar)
    def __call__(self, parser: argparse.ArgumentParser, namespace: argparse.Namespace, 
                 values: str | Sequence[Any] | None, option_string: str | None = None) -> None:
        devicename = values[0]
        try:
            out = '\n'
            dp = DeviceProxy(devicename)
            state = dp.State()
            out += f'  Device: {devicename}\n  State: {state}\n'
            print(out)
        except Exception as ex:
            raise ex
        return

class getStatusAction(argparse.Action):
    def __init__(self, option_strings: Sequence[str], dest: str, nargs: int | str | None = None, 
                 const: _T | None = None, default: _T | str | None = None, type: Callable[[str], _T] | argparse.FileType | None = None, 
                 choices: Iterable[_T] | None = None, required: bool = False, help: str | None = None, 
                 metavar: str | tuple[str, ...] | None = None) -> None:
        super().__init__(option_strings, dest, nargs, const, default, type, choices, required, help, metavar)
    def __call__(self, parser: argparse.ArgumentParser, namespace: argparse.Namespace, 
                 values: str | Sequence[Any] | None, option_string: str | None = None) -> None:
        devicename = values[0]
        try:
            out = '\n'
            dp = DeviceProxy(devicename)
            status = dp.Status()
            out += f'  Device: {devicename}\n  Status: {status}\n'
            print(out)
        except Exception as ex:
            raise ex
        return

class listAttributesAction(argparse.Action):
    def __init__(self, option_strings: Sequence[str], dest: str, nargs: int | str | None = None, 
                 const: _T | None = None, default: _T | str | None = None, type: Callable[[str], _T] | argparse.FileType | None = None, 
                 choices: Iterable[_T] | None = None, required: bool = False, help: str | None = None, 
                 metavar: str | tuple[str, ...] | None = None) -> None:
        super().__init__(option_strings, dest, nargs, const, default, type, choices, required, help, metavar)
    def __call__(self, parser: argparse.ArgumentParser, namespace: argparse.Namespace, 
                 values: str | Sequence[Any] | None, option_string: str | None = None) -> None:
        devicename = values[0]
        try:
            out = f'\n  Device: {devicename}\n  Attributes:\n'
            dp = DeviceProxy(devicename)
            attrlist = dp.attribute_list_query()
            for attr in attrlist:
                out += f'   - {attr.name}\n'
            print(out)
        except Exception as ex:
            raise ex
        return

class readAttributeAction(argparse.Action):
    def __init__(self, option_strings: Sequence[str], dest: str, nargs: int | str | None = None, 
                 const: _T | None = None, default: _T | str | None = None, type: Callable[[str], _T] | argparse.FileType | None = None, 
                 choices: Iterable[_T] | None = None, required: bool = False, help: str | None = None, 
                 metavar: str | tuple[str, ...] | None = None) -> None:
        super().__init__(option_strings, dest, nargs, const, default, type, choices, required, help, metavar)
    def __call__(self, parser: argparse.ArgumentParser, namespace: argparse.Namespace, 
                 values: str | Sequence[Any] | None, option_string: str | None = None) -> None:
        devicename = values[0]
        attrname = values[1]
        try:
            out = '\n'
            dp = DeviceProxy(devicename)
            attr = dp.attribute_query(attrname)
            val = dp.read_attribute(attr.name).value
            out += f'  Device: {devicename}\n  Attribute: {attr.name}\n  Value: {val}\n'
            print(out)
        except Exception as ex:
            raise ex
        return

def main():
    parser = argparse.ArgumentParser(prog='atclip',
                                    formatter_class=argparse.RawDescriptionHelpFormatter,
                                    description='   ATCLIP - Tango ATK Command LIne in Python',
                                    epilog=textwrap.dedent('''\
                                                            Arguments:
                                                                device -> [str] tango device name xxx/yyy/zzz
                                                                attribute -> [str] tango device attibute
                                                            '''),
                                    conflict_handler='resolve')

    command = parser.add_argument_group('Commands', 
                                        conflict_handler='resolve')
    
    command.add_argument('--state',
                         nargs=1,
                         help='print hosts list',
                         metavar='[DEVICE]',
                         action=getStateAction)
    
    command.add_argument('--status',
                         nargs=1,
                         help='print servers info for a specified host',
                         metavar='[DEVICE]',
                         action=getStatusAction)
    
    command.add_argument('--list_attr',
                         nargs=1,
                         help='print running server for a specified host',
                         metavar='[DEVICE]',
                         action=listAttributesAction)
    
    command.add_argument('--read_attr',
                         nargs=2,
                         help='print stopped servers for a specified host',
                         metavar=('[DEVICE]','[ATTRIBUTE]'),
                         action=readAttributeAction)

    if len(sys.argv) >1:
        parser.parse_args(sys.argv[1:])
    else:
        parser.print_help()

if __name__ == '__main__':
    main()