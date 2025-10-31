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

class listHostsAction(argparse.Action):
    def __init__(self, option_strings: Sequence[str], dest: str, nargs: int | str | None = None, 
                 const: _T | None = None, default: _T | str | None = None, type: Callable[[str], _T] | argparse.FileType | None = None, 
                 choices: Iterable[_T] | None = None, required: bool = False, help: str | None = None, 
                 metavar: str | tuple[str, ...] | None = None) -> None:
        super().__init__(option_strings, dest, nargs, const, default, type, choices, required, help, metavar)
    def __call__(self, parser: argparse.ArgumentParser, namespace: argparse.Namespace, 
                 values: str | Sequence[Any] | None, option_string: str | None = None) -> None:
        try:
            out = '\n  Hosts\n'
            db = Database()
            hosts = db.get_host_list()
            for host in hosts:
                out += f'\n  {host}'
            out += '\n'
            print(out)
        except Exception as ex:
            raise ex
        return

class listServersAction(argparse.Action):
    def __init__(self, option_strings: Sequence[str], dest: str, nargs: int | str | None = None, 
                 const: _T | None = None, default: _T | str | None = None, type: Callable[[str], _T] | argparse.FileType | None = None, 
                 choices: Iterable[_T] | None = None, required: bool = False, help: str | None = None, 
                 metavar: str | tuple[str, ...] | None = None) -> None:
        super().__init__(option_strings, dest, nargs, const, default, type, choices, required, help, metavar)
    def __call__(self, parser: argparse.ArgumentParser, namespace: argparse.Namespace, 
                 values: str | Sequence[Any] | None, option_string: str | None = None) -> None:
        host = values[0]
        try:
            db = Database()
            servers = db.get_host_server_list(host)
            out = f'\n  Host: {host}\n\n'
            mserv = 0
            for server in servers:
                if len(server)>mserv:
                    mserv = len(server)
            mserv += 2
            out += '  Servers'+'Controlled'.rjust(16+(mserv-len('  Server')))+'Level\n\n'.rjust(10)
            for server in servers:
                serverinfo = db.get_server_info(server)
                out += f'  {serverinfo.name}'+f'{serverinfo.mode}'.rjust(11+mserv-len(serverinfo.name))+f'{serverinfo.level}\n'.rjust(11)
            print(out)
        except Exception as ex:
            raise ex
        return

class listRunningServersAction(argparse.Action):
    def __init__(self, option_strings: Sequence[str], dest: str, nargs: int | str | None = None, 
                 const: _T | None = None, default: _T | str | None = None, type: Callable[[str], _T] | argparse.FileType | None = None, 
                 choices: Iterable[_T] | None = None, required: bool = False, help: str | None = None, 
                 metavar: str | tuple[str, ...] | None = None) -> None:
        super().__init__(option_strings, dest, nargs, const, default, type, choices, required, help, metavar)
    def __call__(self, parser: argparse.ArgumentParser, namespace: argparse.Namespace, 
                 values: str | Sequence[Any] | None, option_string: str | None = None) -> None:
        host = values[0]
        controlled = bool(int(values[1]))
        try:
            out = '\n  Running Servers\n\n'
            dp = DeviceProxy(f'tango/admin/{host}')
            runser = dp.DevGetRunningServers(controlled)
            for ser in runser: out += f'  {ser}\n'
            print(out)
        except Exception as ex:
            raise ex
        return

class listStoppedServersAction(argparse.Action):
    def __init__(self, option_strings: Sequence[str], dest: str, nargs: int | str | None = None, 
                 const: _T | None = None, default: _T | str | None = None, type: Callable[[str], _T] | argparse.FileType | None = None, 
                 choices: Iterable[_T] | None = None, required: bool = False, help: str | None = None, 
                 metavar: str | tuple[str, ...] | None = None) -> None:
        super().__init__(option_strings, dest, nargs, const, default, type, choices, required, help, metavar)
    def __call__(self, parser: argparse.ArgumentParser, namespace: argparse.Namespace, 
                 values: str | Sequence[Any] | None, option_string: str | None = None) -> None:
        host = values[0]
        controlled = bool(int(values[1]))
        try:
            out = '\n  Running Servers\n\n'
            dp = DeviceProxy(f'tango/admin/{host}')
            stopser = dp.DevGetStopServers(controlled)
            for ser in stopser: out += f'  {ser}\n'
            print(out)
        except Exception as ex:
            raise ex
        return

class startServerAction(argparse.Action):
    def __init__(self, option_strings: Sequence[str], dest: str, nargs: int | str | None = None, 
                 const: _T | None = None, default: _T | str | None = None, type: Callable[[str], _T] | argparse.FileType | None = None, 
                 choices: Iterable[_T] | None = None, required: bool = False, help: str | None = None, 
                 metavar: str | tuple[str, ...] | None = None) -> None:
        super().__init__(option_strings, dest, nargs, const, default, type, choices, required, help, metavar)
    def __call__(self, parser: argparse.ArgumentParser, namespace: argparse.Namespace, 
                 values: str | Sequence[Any] | None, option_string: str | None = None) -> None:
        host = values[0]
        server = values[1]
        try:
            out = '\n'
            dp = DeviceProxy(f'tango/admin/{host}')
            dp.DevStart(f'{server}')
            out += f'Started server {server} on host {host}\n'
            print(out)
        except Exception as ex:
            raise ex
        return

class startAllServersAction(argparse.Action):
    def __init__(self, option_strings: Sequence[str], dest: str, nargs: int | str | None = None, 
                 const: _T | None = None, default: _T | str | None = None, type: Callable[[str], _T] | argparse.FileType | None = None, 
                 choices: Iterable[_T] | None = None, required: bool = False, help: str | None = None, 
                 metavar: str | tuple[str, ...] | None = None) -> None:
        super().__init__(option_strings, dest, nargs, const, default, type, choices, required, help, metavar)
    def __call__(self, parser: argparse.ArgumentParser, namespace: argparse.Namespace, 
                 values: str | Sequence[Any] | None, option_string: str | None = None) -> None:
        host = values[0]
        try:
            out = '\n'
            dp = DeviceProxy(f'tango/admin/{host}')
            for i in range(5):
                dp.DevStartAll(i)
            out += f'Started all servers on host {host}\n'
            print(out)
        except Exception as ex:
            raise ex
        return

class stopServerAction(argparse.Action):
    def __init__(self, option_strings: Sequence[str], dest: str, nargs: int | str | None = None, 
                 const: _T | None = None, default: _T | str | None = None, type: Callable[[str], _T] | argparse.FileType | None = None, 
                 choices: Iterable[_T] | None = None, required: bool = False, help: str | None = None, 
                 metavar: str | tuple[str, ...] | None = None) -> None:
        super().__init__(option_strings, dest, nargs, const, default, type, choices, required, help, metavar)
    def __call__(self, parser: argparse.ArgumentParser, namespace: argparse.Namespace, 
                 values: str | Sequence[Any] | None, option_string: str | None = None) -> None:
        host = values[0]
        server = values[1]
        try:
            out = '\n'
            dp = DeviceProxy(f'tango/admin/{host}')
            dp.DevStop(f'{server}')
            out += f'Stopped server {server} on host {host}\n'
            print(out)
        except Exception as ex:
            raise ex
        return

class stopAllServersAction(argparse.Action):
    def __init__(self, option_strings: Sequence[str], dest: str, nargs: int | str | None = None, 
                 const: _T | None = None, default: _T | str | None = None, type: Callable[[str], _T] | argparse.FileType | None = None, 
                 choices: Iterable[_T] | None = None, required: bool = False, help: str | None = None, 
                 metavar: str | tuple[str, ...] | None = None) -> None:
        super().__init__(option_strings, dest, nargs, const, default, type, choices, required, help, metavar)
    def __call__(self, parser: argparse.ArgumentParser, namespace: argparse.Namespace, 
                 values: str | Sequence[Any] | None, option_string: str | None = None) -> None:
        host = values[0]
        try:
            out = '\n'
            dp = DeviceProxy(f'tango/admin/{host}')
            for i in range(5):
                dp.DevStopAll(i)
            out += f'Stopped all server on host {host}\n'
            print(out)
        except Exception as ex:
            raise ex
        return

class killServerAction(argparse.Action):
    def __init__(self, option_strings: Sequence[str], dest: str, nargs: int | str | None = None, 
                 const: _T | None = None, default: _T | str | None = None, type: Callable[[str], _T] | argparse.FileType | None = None, 
                 choices: Iterable[_T] | None = None, required: bool = False, help: str | None = None, 
                 metavar: str | tuple[str, ...] | None = None) -> None:
        super().__init__(option_strings, dest, nargs, const, default, type, choices, required, help, metavar)
    def __call__(self, parser: argparse.ArgumentParser, namespace: argparse.Namespace, 
                 values: str | Sequence[Any] | None, option_string: str | None = None) -> None:
        host = values[0]
        server = values[1]
        try:
            out = '\n'
            dp = DeviceProxy(f'tango/admin/{host}')
            dp.HardKillServer(f'{server}')
            out += f'Killed server {server} on host {host}\n'
            print(out)
        except Exception as ex:
            raise ex
        return

class getInfoAction(argparse.Action):
    def __init__(self, option_strings: Sequence[str], dest: str, nargs: int | str | None = None, 
                 const: _T | None = None, default: _T | str | None = None, type: Callable[[str], _T] | argparse.FileType | None = None, 
                 choices: Iterable[_T] | None = None, required: bool = False, help: str | None = None, 
                 metavar: str | tuple[str, ...] | None = None) -> None:
        super().__init__(option_strings, dest, nargs, const, default, type, choices, required, help, metavar)
    def __call__(self, parser: argparse.ArgumentParser, namespace: argparse.Namespace, 
                 values: str | Sequence[Any] | None, option_string: str | None = None) -> None:
        server = values[0]
        try:
            out = '\n'
            db = Database()
            info = db.get_server_info(server)
            out += f'  Server: {info.name}\n  Host: {info.host}\n  Controlled: {info.mode}\n  Level: {info.level}\n'
            print(out)
        except Exception as ex:
            raise ex
        return
    
class saveInfoAction(argparse.Action):
    def __init__(self, option_strings: Sequence[str], dest: str, nargs: int | str | None = None, 
                 const: _T | None = None, default: _T | str | None = None, type: Callable[[str], _T] | argparse.FileType | None = None, 
                 choices: Iterable[_T] | None = None, required: bool = False, help: str | None = None, 
                 metavar: str | tuple[str, ...] | None = None) -> None:
        super().__init__(option_strings, dest, nargs, const, default, type, choices, required, help, metavar)
    def __call__(self, parser: argparse.ArgumentParser, namespace: argparse.Namespace, 
                 values: str | Sequence[Any] | None, option_string: str | None = None) -> None:
        info = DbServerInfo()
        info.name = values[0]
        info.host = values[1]
        info.mode = int(values[2])
        info.level = int(values[3])
        try:
            out = '\n'
            db = Database()
            db.put_server_info(info)
            dp = DeviceProxy(f'tango/admin/{info.host}')
            dp.UpdateServersInfo()
            out += f'  Added new server\n  Server: {info.name}\n  Host: {info.host}\n  Controlled: {info.mode}\n  Level: {info.level}\n'
            print(out)
        except Exception as ex:
            raise ex
        return

def main():
    parser = argparse.ArgumentParser(prog='aclip',
                                    formatter_class=argparse.RawDescriptionHelpFormatter,
                                    description='   ACLIP - Tango Astor Command LIne in Python',
                                    epilog=textwrap.dedent('''\
                                                            Arguments:
                                                                server -> [str] server name in server/instance form
                                                                hostname -> [str] hostname where server is registered
                                                                controlled -> [0/1] server startup is controlled by Starter
                                                                startup -> [int, 0+] server Starter startup level
                                                            '''),
                                    conflict_handler='resolve')

    command = parser.add_argument_group('Commands', 
                                        conflict_handler='resolve')
    
    command.add_argument('--hosts',
                         nargs=0,
                         help='print hosts list',
                         const=True,
                         action=listHostsAction)
    
    command.add_argument('--servers',
                         nargs=1,
                         help='print servers info for a specified host',
                         metavar='[HOSTNAME]',
                         action=listServersAction)
    
    command.add_argument('--running',
                         nargs=2,
                         help='print running server for a specified host',
                         metavar=('[HOSTNAME]','[CONTROLLED]'),
                         action=listRunningServersAction)
    
    command.add_argument('--stopped',
                         nargs=2,
                         help='print stopped servers for a specified host',
                         metavar=('[HOSTNAME]','[CONTROLLED]'),
                         action=listStoppedServersAction)
    
    command.add_argument('--start',
                         nargs=2,
                         help='start server on a specified host',
                         metavar=('[HOSTNAME]','[SERVER]'),
                         action=startServerAction)

    command.add_argument('--start_all',
                         nargs=1,
                         help='start all servers on a specified host',
                         metavar='[HOSTNAME]',
                         action=startAllServersAction)
    
    command.add_argument('--stop',
                         nargs=2,
                         help='stop server on a specified host',
                         metavar=('[HOSTNAME]','[SERVER]'),
                         action=stopServerAction)
    
    command.add_argument('--stop_all',
                         nargs=1,
                         help='stop all servers on a specified host',
                         metavar='[HOSTNAME]',
                         action=stopAllServersAction)
    
    command.add_argument('--kill',
                         nargs=2,
                         help='kill server on a specified host',
                         metavar=('[HOSTNAME]','[SERVER]'),
                         action=killServerAction)
    
    command.add_argument('--get_info',
                         nargs=1,
                         help='print server info',
                         metavar='[SERVER]',
                         action=getInfoAction)
    
    command.add_argument('--save_info',
                         nargs=4,
                         help='save server info',
                         metavar=('[SERVER]','[HOSTNAME]','[CONTROLLED]','[STARTUP]'),
                         action=saveInfoAction)
    
    if len(sys.argv) >1:
        parser.parse_args(sys.argv[1:])
    else:
        parser.print_help()

if __name__ == '__main__':
    main()