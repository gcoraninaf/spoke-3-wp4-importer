#!/usr/bin/env python3

# import os library and check and set 'TANGO_HOST' and 'TANGO_HOME' environment variables
# useful if the code has been launched by not the same user that initially set Tango at installation
import os

if 'TANGO_HOST' not in os.environ:
    os.environ['TANGO_HOST'] = 'host:port'
if 'TANGO_HOME' not in os.environ:
    os.environ['TANGO_HOME'] = '/path/to/tango/home'

import mariadb, time, hashlib, datetime, queue, fcntl, threading, json, json_fix, requests, tango, inotify.adapters, inotify.constants
from tango.server import Device, DeviceMeta, attribute, device_property, class_property, command, run
from pathlib import Path
from errno import EINTR, EAGAIN
from typing import NamedTuple, Tuple
from rucio.client import Client
from rucio.client.uploadclient import UploadClient, InputValidationError, RSEWriteBlocked, NoFilesUploaded, NotAllFilesUploaded
from xml.etree import ElementTree as et
import multiprocessing as mp
import psycopg as pg
import h5py as h5
from astropy.io import fits
import numpy as np

json.fallback_table[np.ndarray] = lambda array: array.tolist()

class Configuration(NamedTuple):
    '''
    Configuration object class\n
    Stores information about how to setup the server
    '''
    watchpath: str
    "Complete string path to the monitored folder"
    workernumber: int
    "Number of worker instances to be created to ingest concurrently"
    sleeptime: int
    "Amount of time the poller will sleep each cycle in milliseconds"
    waittime: int
    "Amount of time the worker will sleep each cycle in milliseconds"
    connectionnumber: int
    "Amount of connections with the data model database created per pool"
    iNotifyMask: int
    "Integer representation of the list of events the poller will look for watching the watchpath folder expressed"
    
    def getWatchPath(self) -> str:
        '''
        Returns the path to the directory the server has to monitor.


        Returns
        -------
        watchpath: str
            The path to the monitored folder.
        '''
        return self.watchpath
    
    def getWorkerNumber(self) -> int:
        '''
        Returns the number of worker threads the server is going to open to store the data.


        Returns
        -------
        workernumber: int
            The number of worker instance(s) to be initiated.
        '''
        return self.workernumber
    
    def getSleepTime(self) -> int:
        '''
        Returns the time in seconds the eventLoop is going to sleep after every cycle.


        Returns
        -------
        sleeptime: int
            The sleep time in milliseconds.
        '''
        return self.sleeptime
    
    def getWaitTime(self) -> int:
        '''
        Returns the time in seconds the workerLoop is going to wait after every cycle.


        Returns
        -------
        waittime: int
            The wait time in milliseconds.
        '''
        return self.waittime
    
    def getConnectionNumber(self) -> int:
        '''
        Returns the number of connections opened toward the database for each table.


        Returns
        -------
        connectionnumber: int
            The number of connections opened to the database.
        '''
        return self.connectionnumber
    
    def getInotifyMask(self) -> int:
        '''
        Returns the decimal value of the combined bitmask obtained from the list of events required to monitor.


        Returns
        -------
        iNotifyMask: int
            The bitmask of monitored events in decimal value.
        '''
        return self.iNotifyMask
    
class Mapping(NamedTuple):
    '''
    Mapping object class\n
    Stores information about the storing of a single metadata key and where and how to find it in the header of the file
    '''

    columnname: str
    "Name of the column in the specific table of the metadata archiving database."
    columntype: str
    "Type of the data inserted in the column."
    keyHDU: int
    "Header unit where the key should be present."
    keyone: str
    "Fisrt possible value for the key."
    keytwo: str
    "Second possible value for the key."
    mandatory: bool
    "Boolean indicating if the key is mandatory."

    def getColumnName(self) -> str:
        '''
        Returns the name of the column in the specific table of the metadata archiving database.


        Returns
        -------
        columnname: str
            The name of the column.
        '''
        return self.columnname
    
    def getColumnType(self) -> str:
        '''
        Returns the type of the data inserted in the column.


        Returns
        -------
        columntype: str
            The type of the column.
        '''
        return self.columntype
    
    def getKeyHDU(self) -> int:
        '''
        Returns the header unit where the key should be present.


        Returns
        -------
        keyHDU: int
            The header unit of the key.
        '''
        return self.keyHDU
    
    def getKeyOne(self) -> str:
        '''
        Returns the fisrt possible value for the key.


        Returns
        -------
        keyone: str
            The first possible value of the key.
        '''
        return self.keyone
    
    def getKeyTwo(self) -> str:
        '''
        Returns the second possible value for the key.


        Returns
        -------
        keytwo: str
            The second possible value of the key.
        '''
        return self.keytwo
    
    def isMandatory(self) -> bool:
        '''
        Returns a boolean indicating if the key is mandatory.


        Returns
        -------
        mandatory: bool
            True/False if key is mandatory/not mandatory.
        '''
        return self.mandatory

class Destination(NamedTuple):
    '''
    Destination object class\n
    Stores information obtained from the database about the final metadata archiving database and table and the final file storage path
    '''

    host: str
    "Host of the metadata database to connect to."
    port: int
    "Port of the metadata database to connect to."
    user: str
    "User of the metadata database to connect to."
    password: str
    "Password of the user of the metadata database to connect to."
    schema: str
    "Schema of the metadata database to connect to."
    table: str
    "Table of the metadata database to connect to."
    rse: str
    "Path to the complete output file storage folder."
    did_scope: str
    "Name of the folder where the output file will be saved."
    mappingvector: list[Mapping]
    "List of mapping objects related to the table where metadata will be stored."
        
    def getHost(self) -> str:
        '''
        Returns the host for the metadata archiving database.


        Returns
        -------
        host: str
            The name of the host.
        '''
        return self.host
    
    def getPort(self) -> int:
        '''
        Returns the port to connect to the metadata archiving database.


        Returns
        -------
        port: int
            The number of the port.
        '''
        return self.port
    
    def getUser(self) -> str:
        '''
        Returns the user that has access to the metadata archiving database.


        Returns
        -------
        user: str
            The name of the user.
        '''
        return self.user
    
    def getPassword(self) -> str:
        '''
        Returns the password for the user required to access the metadata archiving database.


        Returns
        -------
        password: str
            The value of the password.
        '''
        return self.password
    
    def getSchema(self) -> str:
        '''
        Returns the name of the metadata archiving database.


        Returns
        -------
        schema: str
            The name of the database.
        '''
        return self.schema
    
    def getTable(self) -> str:
        '''
        Returns the name of the specific table of the metadata archiving database.


        Returns
        -------
        table: str
            The name of the table.
        '''
        return self.table
    
    def getRSE(self) -> str:
        '''
        Returns the name of the Rucio Storage Element where the archived file is going to be stored.


        Returns
        -------
        rse: str
            The name of the RSE.
        '''
        return self.rse
    
    def getDidScope(self) -> str:
        '''
        Returns the name of the scope where the file is going to be stored.


        Returns
        -------
        scope: str
            The name of the scope.
        '''
        return self.did_scope
    
    def getMappingVector(self) -> list[Mapping]:
        '''
        Returns the list of Mapping objects associated to this Destination.


        Returns
        -------
        mappingvector: list[Mapping]
            The list of the Mapping objects.
        '''
        return self.mappingvector

class MainKey(NamedTuple):
    '''
    MainKey object class\n
    Stores information obtained from the database about a specific MainKey
    '''

    name: str
    "Name of the main key as saved in the database."
    keyvalue: str
    "Value to be found in the file associated to the unique identifying key."
    destination: Destination
    "Destination object containing all the values related to where the file and its metadata are going to be stored."
    
    def getName(self) -> str:
        '''
        Returns the name of the main key.


        Returns
        -------
        name: str
            The name of the main key.
        '''
        return self.name
    
    def getKeyValue(self) -> str:
        '''
        Returns the value that should be associated with the required key in order to compare it with the one present in the metadata of the file to archive.


        Returns
        -------
        keyvalue: str
            The value associated the key.
        '''
        return self.keyvalue
    
    def getDestination(self) -> Destination:
        '''
        Returns the Destination object associated to this MainKey.


        Returns
        -------
        destination: Destination
            The Destination object associated to this MainKey.
        '''
        return self.destination

class DMDBImporter:
    '''
    DMDBImporter object class\n
    It manages the connection with the data model database and retrives data from the same database about the destination table and the mapping model of each key in the MainKey list.
    
    Parameters
    ----------
    host: str
        Host of the data model database to connect to.
    port: int
        Port of the data model database to connect to.
    user: str
        User of the data model database to connect to.
    password: str
        Password of the user of the data model database to connect to.
    schema: str
        Schema of the data model database to connect to.
    mainKeyTable: str
        Table of the data model database where the main keys information are stored to connect to.
    destinationTable: str
        Table of the data model database where the files and metadata destinations information are stored to connect to.
    mappingTable: str
        Table of the data model database where the mapping information for each single column entry are stored to connect to.
    '''

    def __init__(self, host: str, port: int, user: str, password: str, schema: str, mainKeyTable: str, destinationTable: str, mappingTable: str) -> None:
        '''
        Initialization function of the DMDBImporter class.
        '''
        self.host = host
        self.port = port
        self.user = user
        self.password = password
        self.schema = schema
        self.mainKeyTable = mainKeyTable
        self.destinationTable = destinationTable
        self.mappingTable = mappingTable
    
    def connect(self) -> mariadb.Connection:
        '''
        Returns a connection to mariadb using the user, password, host and database values given to the DMDBImporter at initialization.

        Returns
        -------
        cnx: MariaDB Connection
            The connection to the MariaDB database.
        '''
        self.cnx = mariadb.connect(
            user = self.user,
            password = self.password,
            host = self.host,
            database = self.schema
            )
        return self.cnx

    def isconnected(self) -> bool:
        '''
        Checks if the connection to the database is still available, returns "True" if so, "False" otherwise.

        Returns
        -------
        bool
            True if connected, False otherwise
        '''
        try:
            self.cnx.ping()
        except:
            return False
        return True

    def disconnect(self) -> None:
        '''
        Closes the connection to the database.
        '''
        self.cnx.close()
    
    def retrieveMainKeyList(self, mainKeyList: list[str]) -> list[MainKey]:
        '''
        Returns the list of main keys as MainKey objects with associated data gathered from the database.

        Parameters
        ----------
        mainKeyList: list[str]
            List of the names of the main keys used as unique identifiers.
        
        
        Returns
        -------
        mainKeyVector: list[MainKey]
            List containing the initiated MainKey objects.
        '''
        mainKeyVector = []
        for i in mainKeyList:
            mainKeyVector.append(self.getMainKey(i))
        return mainKeyVector
    
    def retrieveMainKey(self, mainKey: str) -> MainKey:
        '''
        Unused version of the retrieveMainKeyList function for only one key.

        Parameters
        ----------
        mainKey: str
            Name of the main key used as unique identifiers.
        
        
        Returns
        -------
        mainKey: MainKey
            The initiated MainKey object.
        '''
        return self.getMainKey(mainKey)
    
    def getMainKey(self, mainKeyName: str) -> MainKey:
        '''
        Returns a MainKey object for the given mainKeyName filling the required data by querying the mainKeyTable given to the DMDBImporter object at initialization.

        Parameters
        ----------
        mainKeyName: str
            Name of the MainKey used as unique identifying key as saved in the database.
        
        
        Returns
        -------
        mainKey: MainKey
            MainKey object associated to the given mainKeyName.
        '''
        cursor = self.cnx.cursor()
        query = ('SELECT name, key_value, dest_id '
                 f'FROM {self.mainKeyTable} WHERE name = \'{mainKeyName}\'')
        cursor.execute(query)
        row = cursor.fetchone()
        cursor.close()
        name = row[0]
        keyValue = row[1]
        destID = row[2]
        destination = self.getDestination(destID)
        mainKey = MainKey(name, keyValue, destination)
        return mainKey
    
    def getDestination(self, destID: int) -> Destination:
        '''
        Returns a Destination object for the given destinationId filling the required data by querying the destinationTable given to the DMDBImporter object at initialization.

        Parameters
        ----------
        destinationId: int
            Number identifying the Destination object as entry in the destinationTable of the database.
        
        
        Returns
        -------
        destination: Destination
            Destination object associated to the given destinationId.
        '''
        cursor = self.cnx.cursor()
        query = ('SELECT host, port, user, password, schema_name, table_name, rse, did_scope '
                 f'FROM {self.destinationTable} WHERE id = \'{destID}\'')
        cursor.execute(query)
        row = cursor.fetchone()
        cursor.close()
        host = row[0]
        port = row[1]
        user = row[2]
        password = row[3]
        schema = row[4]
        table = row[5]
        rse = row[6]
        scope = row[7]
        mapping_vector = self.getMapping(destID)
        destination = Destination(host,port,user, password, schema, table, rse, scope, mapping_vector)
        return destination
    
    def getMapping(self, destID: int) -> Mapping:
        '''
        Returns a list of mapping objects for the given destinationId filling the required data by querying the mappingTable given to the DMDBImporter object at initialization.

        Parameters
        ----------
        destinationId: int
            Number identifying the Destination object as entry in the destinationTable of the database.
        
        
        Returns
        -------
        mapping_vector: list[Mapping]
            List of Mapping objects associated to the given destinationId.
        '''
        cursor = self.cnx.cursor()
        query = ('SELECT column_name, column_type, key_hdu, key_one, key_two, mandatory '
                 f'FROM {self.mappingTable} WHERE dest_id = \'{destID}\'')
        cursor.execute(query)
        row = cursor.fetchall()
        cursor.close()
        columnName = [row[i][0] for i in range(len(row))]
        columnType = [row[i][1] for i in range(len(row))]
        keyHDU = [row[i][2] for i in range(len(row))]
        keyone = [row[i][3] for i in range(len(row))]
        keytwo = [row[i][4] for i in range(len(row))]
        mandatory = [row[i][5] for i in range(len(row))]
        mapping_vector = [Mapping(columnName[i], 
                                  columnType[i], 
                                  keyHDU[i],
                                  keyone[i], 
                                  keytwo[i], 
                                  mandatory[i]) 
                                  for i in range(len(row))]
        return mapping_vector

class Device_init:
    pass

class Poller:
    '''
    Poller object class\n
    Contains the main loop that watches the given WatchPath for events and add the files causing those events on the given queue.
    
    Parameters
    ----------
    device_init: Device_init
        Device_init instance that initialized the Poller.
    device: tango.LatestDeviceImpl
        Tango device instance calling the Device_init object.
    inotifier: inotify.adapters.Inotify
        Object that handles the polling and the extraction of information from the events.
    q: mp.Queue
        Queue into which the paths of the file generating the event will be put to be consumed by a worker.
    '''

    def __init__(self, devinit: Device_init, device: tango.LatestDeviceImpl, inot: inotify.adapters.Inotify, q: mp.Queue) -> None:
        '''
        Initialization function of the Poller class.
        '''
        self.devinit = devinit
        self.device = device
        self.inot = inot
        self.egg = q

        self.device.debug_stream(f'[{mp.current_process().name}] Poller.__init__()')
    
    def pollerLoop(self) -> None:
        '''
        Main watching loop, checks for new items in the WatchPath directory and extracts the paths from the events.\n
        Adds the new paths to the queue.
        '''

        self.device.debug_stream(f'[{mp.current_process().name}] Poller.pollerLoop(): starting loop at {datetime.datetime.now().isoformat()}')

        while True:
            self.device.debug_stream(f'[{mp.current_process().name}] Poller.pollerLoop() running')
            try:
                try:
                    bd = self.inot._Inotify__get_block_duration()
                    events = self.inot._Inotify__epoll.poll(bd)
                    if events != []:
                        self.device.debug_stream(f'[{mp.current_process().name}] Poller.pollerLoop() new events found')
                        self.devinit.writeState(tango.DevState.ON)
                        self.devinit.writeStatus('Device found new data')
                        for event in events:
                            for item in self.inot._handle_inotify_event(event[0]):
                                h, tn, wp, fn = item
                                p = wp + '/' + fn
                                path = Path(p)
                                if path.is_file():
                                    self.device.debug_stream(f'[{mp.current_process().name}] Poller.pollerLoop() adding {path} to queue')
                                    self.egg.put(path)
                    else:
                        self.devinit.writeState(tango.DevState.ON)
                        self.devinit.writeStatus('Device running')
                
                except IOError as e:
                    if e.errno != EINTR | EAGAIN:
                        self.devinit.writeState(tango.DevState.ALARM)
                        self.devinit.writeStatus('Poller error on watch path read')
                        raise
                    else:
                        self.devinit.writeState(tango.DevState.ON)
                        self.devinit.writeStatus('Device running')
            
                self.device.debug_stream(f'[{mp.current_process().name}] Poller.pollerLoop() sleep for {self.devinit.sleepTime/1000}')

            except Exception as ex:
                    
                self.device.error_stream(f'[{mp.current_process().name}] Device not running {ex.args}')

                self.devinit.writeState(tango.DevState.ALARM)
                self.devinit.writeStatus(f'{ex.args}')
            
            finally:
                if self.device.processEvent.is_set():
                    break
                time.sleep(self.devinit.sleepTime/1000)

class Worker:
    '''
    Worker object class\n
    Contains the main loop for metadata ingestion of each worker and all the subroutine processes
    to manage the reading of metadata from the file, the writing of those metadata in the database
    and the transfer of the file to the end storage location
    
    Parameters
    ----------
    device: tango.LatestDeviceImpl
        Tango device instance calling the Device_init that initializes this Worker.
    q: mp.Queue
        Queue from which the paths of the files to ingest are retrieved.
    configuration: Configuration
        Configuration object that stores information about how to setup the server.
    mainKeyList: list[MainKey]
        List of MainKey objects used for the ingestion.
    defaultMainKey: MainKey
        Default MainKey object used in the ingestion when the ingestion with other MainKeys fails.
    '''

    def __init__(self, device: tango.LatestDeviceImpl, q: mp.Queue, configuration: Configuration, mainKeyList: list[MainKey], defaultMainKey: MainKey) -> None:
        self.device = device
        self.egg = q
        self.conf = configuration
        self.mkl = mainKeyList
        self.dmk = defaultMainKey

        self.device.debug_stream(f'[{mp.current_process().name}] Worker.__init__()')
    
    def workerLoop(self) -> None:
        '''
        Worker main loop, checks if a new file is inserted in the queue.\n
        If present tries to insert it in the database using the MainKey list or the default MainKey.\n
        Removes the original file at the end.
        '''

        self.device.debug_stream(f'[{mp.current_process().name}] Worker.workerLoop(): starting loop at {datetime.datetime.now().isoformat()}')

        while True:
            self.device.debug_stream(f'[{mp.current_process().name}] Worker.workerLoop() running')
            try:
                origPath: Path = self.egg.get(timeout=1)
                fn = origPath.stem
                completed = False

                self.device.info_stream(f'[{mp.current_process().name}] Worker.workerLoop() processing \'{fn}\'')

                try:
                    try:
                        self.ingestUsingKeyList(origPath)
                        completed = True
                        self.device.incrementRegularCounter()

                        self.device.info_stream(f'[{mp.current_process().name}] Worker.workerLoop() \'{fn}\' archived regularly')

                    except Exception as ex:
                        self.device.error_stream(f'[{mp.current_process().name}] Worker.workerLoop() {ex.args}')

                    if not completed:
                        self.ingestUsingDefaultKey(origPath)
                        completed = True
                        self.device.incrementWarningCounter()

                        self.device.warn_stream(f'[{mp.current_process().name}] Worker.workerLoop() \'{fn}\' archived in default MainKey')

                    if completed:
                        for i in ['AstroElementary','CompleteSource','Match']:
                            if i in origPath.stem:
                                os.remove(f'/path/to/gaia/data/{origPath.stem}.7z')
                        os.remove(origPath)
                        
                except Exception as ex:
                    self.device.error_stream(f'[{mp.current_process().name}] Worker.workerLoop() {ex.args}')

                if not completed:
                    self.device.incrementErrorCounter()

                    self.device.error_stream(f'[{mp.current_process().name}] Worker.workerLoop() \'{fn}\' not archived')
            
            except queue.Empty:
                pass
            
            except Exception as ex:
                self.device.error_stream(f'[{mp.current_process().name}] Worker.workerLoop() {ex.args}')

            finally:
                if self.device.processEvent.is_set():
                    self.device.debug_stream(f'[{mp.current_process().name}] Worker.workerLoop() processEvent set - breaking')
                    break
                time.sleep(self.conf.getWaitTime()/1000)
    
    def ingestUsingKeyList(self, origPath: str | os.PathLike) -> Path:
        '''
        It checks if the value related to the main key attribute of each MainKey in the list retrieved from the header of the file is equal to the value attribute of the same MainKey.\n
        If so, it computes the correct date and starts the processing of the file.
        
        Parameters
        ----------
        origPath: str | Path-like Object
            Path in string or Path-like object form of the original ingesting file.
        file: astropy.io.fits.HDUList | h5py.File
            File opened as a astropy.io.fits.HDUList or as a h5py.File
        fileExt: str
            Extension of the file.
        
        
        Returns
        -------
        pathlib.Path
            The final output Path destination of the ingested file.
        '''    
        self.device.debug_stream(f'[{mp.current_process().name}] Worker.ingestUsingKeyList()')

        origPath = Path(origPath)
        
        found = False
        for key in self.mkl:
            keyValue = key.getKeyValue()

            try:
                if origPath.stem.find(f'{keyValue}') != -1:
                    self.device.debug_stream(f'[{mp.current_process().name}] Worker.ingestUsingKeyList() '
                                            f'mainKey: {key.getName()} '
                                            f'value: {keyValue} ')
                    mainKey = key
                    found = True

            except Exception as ex:
                self.device.debug_stream(f'[{mp.current_process().name}] Worker.ingestUsingKeyList() {ex.args}')
        
        if found:
            self.processFile(origPath, mainKey)
        else:
            raise RuntimeError('Main key not found in mainkey list')
        
        return

    def ingestUsingDefaultKey(self, origPath: str | os.PathLike) -> Path:
        '''
        It creates a date value from the current day of the process and starts the processing of the file using the default MainKey.
        
        Parameters
        ----------
        origPath: str | Path-like Object
            Path in string or Path-like object form of the original ingesting file.
        file: astropy.io.fits.HDUList | h5py.File
            File opened as a astropy.io.fits.HDUList or as a h5py.File
        fileExt: str
            Extension of the file.
        
        
        Returns
        -------
        pathlib.Path
            The final output Path destination of the ingested file.
        '''
        origPath = Path(origPath)

        self.device.debug_stream(f'[{mp.current_process().name}] Worker.ingestUsingDefaultKey()')

        if not self.dmk:
            raise RuntimeError('Default main key not defined')
        
        self.processFile(origPath, self.dmk)

        return
    
    def processFile(self, origPath: str | os.PathLike, key: MainKey) -> Path:
        '''
        Main processing function for the ingestion.\n
        It opens a connection to the database, calculates the checksum before transfer of the file, calls for a check for the possibility of duplicates.\n
        It calls for the extraction of the metadata and for the composition of the ingesting query and executes it.\n
        It uploads the given file in the dedicated Rucio storage.

        Parameters
        ----------
        origPath: str | Path-like Object
            Path in string or Path-like object form of the original ingesting file.
        file: astropy.io.fits.HDUList | h5py.File
            File opened as a astropy.io.fits.HDUList or as a h5py.File
        fileExt: str
            Extension of the file.
        key: MainKey
            The MainKey object, previously retrieved via the ingestUsingKeyList method or the default one, used for the ingestion.
        
        
        Returns
        -------
        pathlib.Path
            The final output Path destination of the ingested file.
        '''
        self.device.debug_stream(f'[{mp.current_process().name}] Worker.processFile()')

        st = datetime.datetime.now()
        origPath = Path(origPath)
        dest = key.getDestination()
        dest = key.getDestination()
        host = dest.getHost()
        port = dest.getPort()
        user = dest.getUser()
        passwd = dest.getPassword()
        dbconfig = f"host={host} port={port} user={user} password={passwd} dbname=spoke3"
        session = pg.connect(conninfo=dbconfig)
        rclient = Client()
        upclient = UploadClient(_client=rclient)
        if dest.getSchema() == 'gaia':
            checksum = hashlib.file_digest(open(f'/path/to/gaia/data/{origPath.stem}.7z', 'rb'), 'md5').hexdigest()
        else:
            checksum = hashlib.file_digest(open(origPath, 'rb'), 'md5').hexdigest()
        pgDup = self.findPGDuplicateMax(session, dest, origPath, checksum)
        didName = self.createDidName(origPath, key, pgDup)
        didName = self.findRucioDuplicateMax(rclient, dest, didName, checksum)
        se = datetime.datetime.now()
        dictlist = self.extractMetadata(origPath, dest.getMappingVector(), dest.getSchema())
        ee = datetime.datetime.now()

        if pgDup!=-1:
            self.device.debug_stream(f'[{mp.current_process().name}] Worker.processFile() Postgres upload')
            ttex = datetime.timedelta()
            ttq = datetime.timedelta()
            for i in dictlist:
                sq = datetime.datetime.now()
                query = self.composeQuery(dest, pgDup, checksum, didName, origPath, i)
                eq = datetime.datetime.now()
                ttq += (eq-sq)
                try:
                    sex = datetime.datetime.now()
                    cursor = session.execute(query)
                    eex = datetime.datetime.now()
                    cursor.close()
                    ttex += (eex-sex)
                except RuntimeError as ex:
                    self.device.error_stream(f'[{mp.current_process().name}] Worker.processFile() RuntimeError {ex.args}')
                    self.device.error_stream(f'[{mp.current_process().name}] Worker.processFile() Query to insert in PG, logging due to error:\n{query}')
                    session.rollback()
                    raise ex
                except Exception as ex:
                    self.device.error_stream(f'[{mp.current_process().name}] Worker.processFile() Exception {ex.args}')
                    self.device.error_stream(f'[{mp.current_process().name}] Worker.processFile() Query to insert in PG, logging due to error:\n{query}')
                    session.rollback()
                    raise ex
            tstart = time.time()
            while True:
                try:
                    self.device.debug_stream(f'[{mp.current_process().name}] Worker.processFile() Rucio upload')
                    if dest.getSchema() == 'gaia':
                        items = [{"path": f'/path/to/gaia/data/{origPath.stem}.7z',
                                "did_scope": dest.getDidScope(),
                                "did_name": didName,
                                "rse": dest.getRSE(),
                                "register_after_upload": True}]
                    else:
                        items = [{"path": origPath,
                                "did_scope": dest.getDidScope(),
                                "did_name": didName,
                                "rse": dest.getRSE(),
                                "register_after_upload": True}]
                    sd = datetime.datetime.now()
                    upclient.upload(items)
                    ed = datetime.datetime.now()
                    if dest.getSchema() == 'gaia':
                        self.device.info_stream(f'[{mp.current_process().name}] Worker.processFile() File {origPath.stem}.7z '
                                                f'uploaded from local physical path /path/to/gaia/data '
                                                f'to endpoint {dest.getRSE()} in Rucio with DID {dest.getDidScope()}:{didName}')
                    else:
                        self.device.info_stream(f'[{mp.current_process().name}] Worker.processFile() File {origPath.name} uploaded from local physical path {origPath.parent} '
                                                f'to endpoint {dest.getRSE()} in Rucio with DID {dest.getDidScope()}:{didName}')
                    break
                except InputValidationError as ex:
                    self.device.error_stream(f'[{mp.current_process().name}] Worker.processFile() InputValidationError {ex.args}')
                    session.rollback()
                    raise ex
                except RSEWriteBlocked as ex:
                    self.device.error_stream(f'[{mp.current_process().name}] Worker.processFile() RSEWriteBlocked {ex.args}')
                    self.device.error_stream(f'[{mp.current_process().name}] Worker.processFile() RSE not available for writing, retry in 5s')
                    session.rollback()
                    time.sleep(5)
                except NoFilesUploaded as ex:
                    self.device.error_stream(f'[{mp.current_process().name}] Worker.processFile() NoFilesUploaded {ex.args}')
                    self.device.error_stream(f'[{mp.current_process().name}] Worker.processFile() No files uploaded, retry in 5s')
                    session.rollback()
                    time.sleep(5)
                except Exception as ex:
                    self.device.error_stream(f'[{mp.current_process().name}] Worker.processFile() Exception {ex.args}')
                    if 'http status code: 500' not in ex.args[0]:
                        session.rollback()
                        raise ex
                finally:
                    if time.time() - tstart > 300:
                        session.rollback()
                        raise TimeoutError(f'[{mp.current_process().name}] Worker.processFile() Internal Rucio server error')
                        
        sm = datetime.datetime.now()
        session.commit()
        em = datetime.datetime.now()
        session.close()
        et = datetime.datetime.now()
        print(
            f'[{datetime.datetime.now().isoformat(" ")}] '+
            f'{et-st} '.rjust(18)+
            f'{ee-se} '.rjust(18)+
            f'{ttex} '.rjust(18)+
            f'{ed-sd} '.rjust(18)+
            f'{em-sm} '.rjust(18)+
            f'<--  {dest.getDidScope()}:{didName}',
            file=open('/path/to/logs/S3Importer_times.log', 'a')
        )

        return
    
    def findPGDuplicateMax(self, session: pg.Connection, dest: Destination, origPath: str | os.PathLike, checksum: str) -> int:
        '''
        Checks if the name and checksum related to the ingesting file are already present in the database, returns a duplicateMax value of -1 if so.\n
        If not it checks for only the name and if present returns a duplicateMax value equal to the number of files with the same name in the database +1, including so the current ingesting file, as they were versions of the same file.\n
        If the file is not present in the database, it returns 0.

        Parameters
        ----------
        session: psycopg.Connection
            Connection session to the database from the pool of the given MainKeys.
        dest: Destination
            Destination object containing the final positions of the file and the metadata.
        origPath: str | Path-like object
            Path in string or Path-like object form of the original ingesting file.
        checksum: int
            md5 hash calculated on the ingesting file.
        
            
        Returns
        -------
        pgduplicateMax: int
            0, 1 + the number of files with the same name already ingested or -1 if it is exactly the same file with the same checksum.
        '''
        self.device.debug_stream(f'[{mp.current_process().name}] Worker.findDuplicateMax()')

        origPath = Path(origPath)

        query_checksum = (f'select max(file_version) from {dest.getSchema()}.{dest.getTable()} '
                          f'where file_name= \'{origPath.stem}\' and checksum = \'{checksum}\'')
        query = (f'select max(file_version) from {dest.getSchema()}.{dest.getTable()} where file_name = \'{origPath.stem}\'')

        self.device.debug_stream(f'[{mp.current_process().name}] Worker.findDuplicateMax() query {query_checksum}')

        cursor = session.execute(query_checksum)
        result_checksum = cursor.fetchall()
        cursor.close()

        pgduplicateMax = 0

        if result_checksum[0][0] != None:
            pgduplicateMax = -1
            fileName = origPath.stem

            self.device.warn_stream(f'[{mp.current_process().name}] Worker.findDuplicateMax() file {fileName} was already ingested -> moved to notnew')

        else:

            self.device.debug_stream(f'[{mp.current_process().name}] Worker.findDuplicateMax() query {query}') 

            cursor = session.execute(query)
            result = cursor.fetchall()

            if result[0][0] != None:
                pgduplicateMax = result[0][0] +1
                
                if pgduplicateMax > 0:
                    fileName = origPath.stem

                    self.device.warn_stream(f'[{mp.current_process().name}] Worker.findDuplicateMax() {fileName} has {pgduplicateMax} duplicate(s) in PostGreSQL')
        
        cursor.close()

        self.device.debug_stream(f'[{mp.current_process().name}] Worker.findDuplicateMax() pgduplicateMax {pgduplicateMax}')

        return pgduplicateMax
    
    def createDidName(self, origPath: str | os.PathLike, key: MainKey, duplicateMax: int) -> str:
        '''
        Creates an initial didName from the ingesting MainKey, adding a suffix "_notnew" if the same file is already present in the database or "_" + duplicateMax if only the same name is present in the database.
        It then adds the "_" + original file name as suffix and returns it.

        Parameters
        ----------
        origPath: str | Path-like object
            Path in string or Path-like object form of the original ingesting file.
        key: MainKey
            The MainKey object, previously retrieved via the ingestUsingKeyList method or the default one, used for the ingestion.
        duplicateMax: int
            0, 1 + the number of files present in the database with the same name already ingested or -1 if exactly the same file with the same checksum is present in the database.
                
            
        Returns
        -------
        didName: str
            Initial didName to be used for the Rucio upload of the file.
        '''
        self.device.debug_stream(f'[{mp.current_process().name}] Worker.createDidName()')

        origPath = Path(origPath)
        didName = f'{key.destination.schema}_{key.destination.table}__{origPath.stem}'
        
        if duplicateMax == -1:
            didName += '__notnew'
        else:
            didName += f'__{duplicateMax}'

        return didName

    def findRucioDuplicateMax(self, rclient: Client, dest: Destination, didName: str, checksum: str) -> str:
        '''
        Checks if the given didName is already present in the Rucio scope associated to the given Destination dest.\n
        If present and with the same checksum, it retries the check adding "_v" + a version number to the didName, until the new didName is available.\n
        If present but not with the same name, it retries the check adding "_" + a "copy" number to the didName, until the new didName is available.\n
        Returns the final didName.

        Parameters
        ----------
        rclient: rucio.client.Client
            Rucio Client instance used to connect to the scope associated to the given destination.
        dest: Destination
            Destination object containing the final positions of the file and the metadata.
        didName: str
            Initially created Data Identifier name submitted to be checked for availability.
        checksum: int
            md5 hash calculated on the ingesting file.
        
            
        Returns
        -------
        tmp_didName: str
            Final didName to be used for the Rucio upload of the file.
        '''
        self.device.debug_stream(f'[{mp.current_process().name}] Worker.findRucioDuplicateMax()')
        
        rDup = 0
        vers = 0
        tmp_didName = didName

        while True:
            try:
                rFile = list(rclient.list_files(scope=f'{dest.getDidScope()}',name=f'{tmp_didName}'))[0]
                md5RFile = rclient.get_metadata(rFile['scope'],rFile['name'])['md5']
                if checksum != md5RFile:
                    vers += 1
                    tmp_didName = didName + f'_v{vers}'
                else:
                    rDup += 1
                    if vers != 0:
                        tmp_didName = didName + f'_v{vers}' + f'_{rDup}'
                    else:
                        tmp_didName = didName + f'_{rDup}'
            except Exception as ex:
                checkfrase = f"Data identifier '{dest.getDidScope()}:{tmp_didName}' not found"
                if checkfrase not in ex.args:
                    self.device.error_stream(f'[{mp.current_process().name}] Worker.findRucioDuplicateMax() {ex.args}')
                    raise ex
                else:
                    break

        return tmp_didName

    def gaiaextract(self, mappingVector: list[Mapping], origPath: str | os.PathLike, i: h5.Group):
        file = h5.File(origPath,driver='stdio')
        dictout = {}
        dictout['key_name'] = i
        for m in mappingVector:
            try:
                base = file[i]
                if m.keytwo:
                    base = base[m.keytwo]
                    if m.keyone in base.attrs.keys():
                        if not isinstance(base.attrs[m.keyone],str):
                            value = base.attrs[m.keyone][()]
                        else:
                            value = base.attrs[m.keyone]
                        if isinstance(value,np.ndarray):
                            value = json.dumps(value)
                            dictout[m.columnname]=value
                        elif isinstance(value,str):
                            if m.columnname == 'TRANSIT_TIME':
                                value = datetime.datetime.fromisoformat(value.strip("\'")[:-3]).isoformat(' ')
                            dictout[m.columnname]=value
                        else:
                            if not np.isnan(value):
                                if 'numpy' in str(type(value)):
                                    value = value.item()
                                dictout[m.columnname]=value
                    elif m.keyone in base.keys():
                        if not isinstance(base[m.keyone],str):
                            value = base[m.keyone][()]
                        else:
                            value = base[m.keyone]
                        if isinstance(value,np.ndarray):
                            value = json.dumps(value)
                            dictout[m.columnname]=value
                        elif isinstance(value,str):
                            if m.columnname == 'TRANSIT_TIME':
                                value = datetime.datetime.fromisoformat(value.strip("\'")[:-3]).isoformat(' ')
                            dictout[m.columnname]=value
                        else:
                            if not np.isnan(value):
                                if 'numpy' in str(type(value)):
                                    value = value.item()
                                dictout[m.columnname]=value
                    else:
                        if m.isMandatory():
                            raise KeyError('No such keywords in the header')
                else:
                    if m.keyone in base.attrs.keys():
                        if not isinstance(base.attrs[m.keyone],str):
                            value = base.attrs[m.keyone][()]
                        else:
                            value = base.attrs[m.keyone]
                        if isinstance(value,np.ndarray):
                            value = json.dumps(value)
                            dictout[m.columnname]=value
                        elif isinstance(value,str):
                            if m.columnname == 'TRANSIT_TIME':
                                value = datetime.datetime.fromisoformat(value.strip("\'")[:-3]).isoformat(' ')
                            dictout[m.columnname]=value
                        else:
                            if not np.isnan(value):
                                if 'numpy' in str(type(value)):
                                    value = value.item()
                                dictout[m.columnname]=value
                    elif m.keyone in base.keys():
                        if not isinstance(base[m.keyone],str):
                            value = base[m.keyone][()]
                        else:
                            value = base[m.keyone]
                        if isinstance(value,np.ndarray):
                            value = json.dumps(value)
                            dictout[m.columnname]=value
                        elif isinstance(value,str):
                            if m.columnname == 'TRANSIT_TIME':
                                value = datetime.datetime.fromisoformat(value.strip("\'")[:-3]).isoformat(' ')
                            dictout[m.columnname]=value
                        else:
                            if not np.isnan(value):
                                if 'numpy' in str(type(value)):
                                    value = value.item()
                                dictout[m.columnname]=value
                    else:
                        if m.isMandatory():
                            raise KeyError('No such keywords in the header')
            except KeyError as ex:
                if m.isMandatory():
                    raise ex
            except Exception as ex:
                self.device.error_stream(f'[{mp.current_process().name}] Worker.gaiaextract() {ex}')
                raise ex
        self.device.debug_stream(f'[{mp.current_process().name}] Worker.gaiaextract() {dictout}')
        return dictout

    def extractMetadata(self, origPath: str | os.PathLike, mappingVector: list[Mapping], schema: str) -> list[dict]:
        '''
        Handles the extraction of the metadata from a given file.\n
        Main changing code for different devices and formats.\n
        At the moment working with Fermi fits and Gaia HDF5 files.

        Parameters
        ----------
        origPath: str | Path-like Object
            Path in string or Path-like object form of the original ingesting file.
        file: astropy.io.fits.HDUList | h5py.File
            File opened as a astropy.io.fits.HDUList or as a h5py.File
        mappingVector: list[Mapping]
            List of Mapping objects containing the metadata keys to be extracted from the file.
        keyvalue: str
            Value associated to the MainKey object, used as discriminant in the ingestUsingKeyList method.
        schema: str
            Database associated to the Destination object of the ingesting file, used to determine which extraction function to use for the file.


        Returns
        -------
        dictlist: list[dict]
            A list of one or more dictionaries containing the metadata extracted from the file in a key-value coupled form.
        '''
        self.device.debug_stream(f'[{mp.current_process().name}] Worker.extractMetadata()')

        origPath = Path(origPath)
        
        match schema:
            
            case 'fermi':
                with fits.open(origPath) as file:
                    dictlist = []
                    dictout = {}
                    dictlist.append(dictout)

                    for m in mappingVector:
                        try:
                            if m.getKeyOne() in file[m.getKeyHDU()].header:
                                if isinstance(file[m.getKeyHDU()].header[m.getKeyOne()],str):
                                    try:
                                        dictout[m.getColumnName()] = datetime.datetime.fromisoformat(file[m.getKeyHDU()].header[m.getKeyOne()]).isoformat(sep=' ')
                                    except ValueError:
                                        dictout[m.getColumnName()] = file[m.getKeyHDU()].header[m.getKeyOne()]
                                else:
                                    dictout[m.getColumnName()] = file[m.getKeyHDU()].header[m.getKeyOne()]
                            else:
                                if m.getKeyTwo() in file[m.getKeyHDU()].header:
                                    if isinstance(file[m.getKeyHDU()].header[m.getKeyTwo()],str):
                                        try:
                                            dictout[m.getColumnName()] = datetime.datetime.fromisoformat(file[m.getKeyHDU()].header[m.getKeyTwo()]).isoformat(sep=' ')
                                        except ValueError:
                                            dictout[m.getColumnName()] = file[m.getKeyHDU()].header[m.getKeyTwo()]
                                    else:
                                        dictout[m.getColumnName()] = file[m.getKeyHDU()].header[m.getKeyTwo()]
                                else:
                                    if m.isMandatory():
                                        raise KeyError('No such keywords in the header')
                        except KeyError as ex:
                            if m.isMandatory():
                                raise ex
                        dictout['WEEK'] = int(origPath.stem[origPath.stem.find('w')+1:][origPath.stem[origPath.stem.find('w')+1:].find('w')+1:][:origPath.stem[origPath.stem.find('w')+1:][origPath.stem[origPath.stem.find('w')+1:].find('w')+1:].find('_')])
            
            case 'gaia':
                dictlist = []
                with h5.File(origPath,driver='stdio') as infile: itemlist = [i for i in infile]
                for i in itemlist: dictlist.append(self.gaiaextract(mappingVector,origPath,i))
        
            case 'spoke3':
                dictlist = []
        
        return dictlist
    
    def composeQuery(self, dest: Destination, duplicateMax: int, checksum: str, didName: str, origPath: str | os.PathLike, metadict: dict) -> str:
        '''
        Main process of creation of the insertion query, adds to the query all those information retrievable from data already stored in variables defined in the program.\n
        Adds to the query the key-value pairs of metadata retrieved from the file and returns the final insertion query.

        Parameters
        ----------
        dest: Destination
            Destination object containing the final positions of the file and the metadata.
        duplicateMax: int
            0, 1 + the number of files present in the database with the same name already ingested or -1 if exactly the same file with the same checksum is present in the database.
        checksum: int
            md5 hash calculated on the ingesting file.
        didName: str
            Final didName to be used for the Rucio upload of the file.
        origPath: str | Path-like object
            Path in string or Path-like object form of the original ingesting file.
        metadict: dict
            Metadata dictionary of the currently ingested file.


        Returns
        -------
        insertQuery: str
            String query to be inserted in the database.
        '''
        self.device.debug_stream(f'[{mp.current_process().name}] Worker.composeQuery()')

        origPath = Path(origPath)

        insertQuery = f'INSERT INTO {dest.getSchema()}.{dest.getTable()}('
        valuesQuery = 'VALUES('

        insertQuery += f'did_rse'
        valuesQuery += f'\'{dest.getRSE()}\''

        insertQuery += f',did_scope'
        valuesQuery += f',\'{dest.getDidScope()}\''

        insertQuery += f',did_name'
        valuesQuery += f',\'{didName}\''

        insertQuery += f',checksum'
        valuesQuery += f',\'{checksum}\''

        insertQuery += f',file_version'
        valuesQuery += f',{duplicateMax}'

        insertQuery += f',file_name'
        valuesQuery += f',\'{origPath.stem}\''

        insertQuery += f',file_extension'
        if 'gaia' in didName:
            valuesQuery += f',\'7z\''
        else:
            valuesQuery += f',\'{origPath.suffix}\''

        if dest.getTable() != 'warning':
            for i in metadict:
                insertQuery += f',{i}'
                if isinstance(metadict[i],str):
                    valuesQuery += f',\'{metadict[i]}\''
                else:
                    valuesQuery += f',{metadict[i]}'
        
        insertQuery += f') {valuesQuery})'

        self.device.debug_stream(f'[{mp.current_process().name}] Worker.composeQuery() query {insertQuery}')

        return insertQuery
    
class S3Importer(Device):
    pass

class Device_init:
    '''
    Device_init object class\n
    Contains the main functions to control the server (start/stop, read/write state/status) and all the functions that must run at start to create
    instances of the various objects used in the ingestion process (Queue, iNotify, ThreadGroup) and to check
    for the integrity of the database (DMDBVerifier).
    
    Parameters
    ----------
    device: tango.LatestDeviceImpl
        Tango device instance calling the Device_init.
    conf: Configuration
        Configuration object that stores information about how to setup the server.
    mainKeyList: list[MainKey]
        List of MainKey objects used for the ingestion.
    defaultMainKey: MainKey
        Default MainKey object used in the ingestion when the ingestion with other MainKeys fails.
    '''

    def __init__(self, device: S3Importer, conf: Configuration, mainKeyList: list[MainKey], defaultMainKey: MainKey) -> None:
        '''
        Initialization function of the Device_init class.
        '''
        self.device = device
        self.conf = conf
        self.wp = self.conf.getWatchPath()
        self.mainKeyList = mainKeyList
        self.defaultMainKey = defaultMainKey
        self.sleepTime = self.conf.getSleepTime()
        self.state = tango.DevState.OFF
        self.status = 'Device not running'
    
    def start(self) -> None:
        '''
        Function executing at the start of the server, calls for all the other initialization functions in the Device_init object.
        '''
        self.device.debug_stream(f'[{mp.current_process().name}] Device_init.start()')

        try:
            self.initQ()
            self.initInot()
            self.initProcessGroup()
        
        except Exception as ex:

            self.device.error_stream(f'[{mp.current_process().name}] Device_init not running: {ex.args[0]}')

            self.writeState(tango.DevState.ALARM)
            self.writeStatus(f'{ex.args[0]}')
    
    def stop(self) -> None:
        '''
        Function executing at the stop of the server, sets an Event which stops all the working threads
        removes the watch and closes the iNotify instance.
        '''
        self.device.debug_stream(f'[{mp.current_process().name}] Device_init.stop()')

        self.device.processEvent.set()
        time.sleep(2)
        for i in self.device.processGroup: 
            if i.is_alive(): i.join()
        self.workerPool.close()
        self.workerPool.join()
        self.inot.remove_watch(self.wp)
        self.writeState(tango.DevState.OFF)
        self.writeStatus('Device not running')
    
    def readState(self) -> tango.DevState:
        '''
        Returns the state of the device.

        Returns
        -------
        state: tango.DevState
            The current state of the device.
        '''
        self.device.debug_stream(f'[{mp.current_process().name}] Device_init.readState()')

        return self.state
    
    def readStatus(self) -> str:
        '''
        Returns the status of the device.

        Returns
        -------
        status: str
            The current status of the device.
        '''
        self.device.debug_stream(f'[{mp.current_process().name}] Device_init.readStatus()')

        return self.status
    
    def writeState(self, state: tango.DevState) -> None:
        '''
        Sets the state of the device to the given state.

        Parameters
        ----------
        state: tango.DevState
            The new state of the device.
        '''
        self.device.debug_stream(f'[{mp.current_process().name}] Device_init.writeState()')

        self.state = state

    def writeStatus(self, status: str) -> None:
        '''
        Sets the status of the device to the given status.

        Parameters
        ----------
        status: str
            The new status of the device.
        '''
        self.device.debug_stream(f'[{mp.current_process().name}] Device_init.writeStatus()')

        self.status = status
    
    def initQ(self) -> None:
        '''
        Creates a new mp.Queue instance and adds to the queue all the files already present in the WatchPath directory.
        '''
        self.device.debug_stream(f'[{mp.current_process().name}] Device_init.initQ()')

        self.egg = mp.Queue()
        if not Path(self.wp).exists():
            raise RuntimeError(f'Watch path \'{self.wp}\' does not exists')
        
        if not Path(self.wp).is_dir():
            raise RuntimeError(f'Watch path \'{self.wp}\' is not a valid directory')

        ld = os.listdir(self.wp)
        
        for i in ld:
            self.device.debug_stream(f'[{mp.current_process().name}] Device_init.initQ(): new element {i} already present in the insertion folder inserted')
            filepath = Path(f'{self.wp}/{i}')
            if os.path.isfile(filepath):
                self.egg.put(filepath)
    
    def initInot(self) -> None:
        '''
        Creates an iNotify instance, registers its file descriptor, adds a watch on the WatchPath directory
        with the mask in the configuration object and registers its watch descriptor.
        '''
        self.device.debug_stream(f'[{mp.current_process().name}] Device_init.initInot()')

        self.inot = inotify.adapters.Inotify()
        inotMask = self.conf.getInotifyMask()
        fd = self.inot._Inotify__inotify_fd

        self.device.debug_stream(f'[{mp.current_process().name}] Device_init.initInot(): FileDescriptor={fd}')

        if fd<0:
            raise RuntimeError('INotify initialization error')
        wd = self.inot.add_watch(self.wp, inotMask)

        self.device.debug_stream(f'[{mp.current_process().name}] Device_init.initInot(): WatchDescriptor={wd}')

        if wd<0:
            raise RuntimeError('INotify add watch error')
        flags = fcntl.fcntl(fd, fcntl.F_GETFL)

        self.device.debug_stream(f'[{mp.current_process().name}] Device_init.initInot(): flags={flags}')

        if flags<0:
            raise RuntimeError('File descriptor get flags error')
        if (fcntl.fcntl(fd, fcntl.F_SETFL, flags | os.O_NONBLOCK)) < 0:
            raise RuntimeError('File descriptor set flags error')
    
    def initProcessGroup(self) -> None:
        '''
        Creates a Poller instance and as many Worker instances as defined by the WorkerNumber in the configuration object, 
        adds them to the device.processGroup list and starts them.
        '''
        self.device.debug_stream(f'[{mp.current_process().name}] Device_init.initTG()')

        poller = Poller(self, self.device, self.inot, self.egg)
        workerNumber = self.conf.getWorkerNumber()
        self.device.processGroup.append(mp.Process(target=poller.pollerLoop, name='pollerLoop'))
        worker = Worker(self.device, self.egg, self.conf, self.mainKeyList, self.defaultMainKey)
        self.workerPool = mp.Pool(workerNumber,worker.workerLoop)
        for i in range(len(self.device.processGroup)): self.device.processGroup[i].start()

class S3Importer(Device):
    '''
    TANGO Device.
    '''
    __metaclass__ = DeviceMeta

    AutoStart = device_property(dtype=bool,doc="Exec On command after init if state is not fault",default_value=False)
    ConnectionNumber = device_property(dtype=int,doc="Number of connection created in connection pool for each database entry in destination table",default_value=2)
    DBType = device_property(dtype=str,doc="Type of database used for the data model storage")
    DefaultMainKey = device_property(dtype=str,doc="Default mainkey used by S3Importer when:\n1) no mainkey match with file\n2) an error occurs during metadata extraction",default_value="NONE")
    EventList = device_property(dtype=(str,),doc="Inotify event that trigger S3Importer new file event. \nAllowed event are:\n* IN_ACCESS\n* IN_MODIFY\n* IN_ATTRIB\n* IN_CLOSE_WRITE\n* IN_CLOSE_NOWRITE\n* IN_OPEN\n* IN_MOVED_FROM\n* IN_MOVED_TO\n* IN_DELETE\n* IN_DELETE_SELF\n* IN_CLOSE\n* IN_MOVE\n* IN_ALL_EVENTS")
    MainKeyList = device_property(dtype=(str,),doc="List of mainkey used by S3Importer when ingesting file")
    SleepTime = device_property(dtype=int,doc="Time S3Importer event loop has to sleep before check for new file",default_value=1000)
    WaitTime = device_property(dtype=int,doc="Time S3Importer has to sleep between new time event and ingestion",default_value=0)
    WatchPath = device_property(dtype=str,doc="Absolute path where S3Importer waits for a new file to ingest")
    WorkerNumber = device_property(dtype=int,doc="Number of worker thread(s) to process new files",default_value=8)
    DMDBHost = device_property(dtype=str,doc="Hostname where data model database is running")
    DMDBPort = device_property(dtype=int,doc="Port where data model database is listening",default_value=3306)
    DMDBUser = device_property(dtype=str,doc="User to login in data model database")
    DMDBPassword = device_property(dtype=str,doc="Password to login in data model database")
    DMDBSchema = device_property(dtype=str,doc="Schema where data model tables are located",default_value="data_model")
    DMDBMainKeyTable = device_property(dtype=str,doc="Main key table name",default_value="mainKey")
    DMDBDestinationTable = device_property(dtype=str,doc="Destination table name",default_value="destination")
    DMDBMappingTable = device_property(dtype=str,doc="Mapping table name",default_value="mapping")
    RegularFileCounter = attribute(dtype=int,access=tango.AttrWriteType.READ,doc="Indicate file correctly ingested")
    WarningFileCounter = attribute(dtype=int,access=tango.AttrWriteType.READ,doc="Indicate file ingested in default mainKey")
    ErrorFileCounter = attribute(dtype=int,access=tango.AttrWriteType.READ,doc="Indicate file not ingested due to an error")
    
    def init_device(self) -> None:
        '''
        Tango init_device method. Default implementation calls get_device_properties().\n
        Intialize the device.\n
        Creates the iNotify mask, initializes the Configuration object, retrieves the data model initializing all the related objects and initializes the Device_init object that takes care of te monitoring and processing of the files.\n
        If Autostart is set to True, it calls the On method.
        '''
        self.info_stream(f"In init_device() {datetime.datetime.now().isoformat(' ')}")
        super().init_device()
        self.attr_RegularFileCounter_read = 0
        self.attr_WarningFileCounter_read = 0
        self.attr_ErrorFileCounter_read = 0
        if self.get_state() != tango.DevState.FAULT:
            try:    
                self.iNotifyMask = self.create_inotify_mask(self.EventList)
                self.debug_stream(f'S3Importer.init_device() INotifyMask = {self.iNotifyMask}')
                self.conf = Configuration(self.WatchPath, self.WorkerNumber, self.SleepTime, self.WaitTime, self.ConnectionNumber, self.iNotifyMask)
                self.debug_stream('S3Importer.init_device() Configuration object created')
                self.dMDBImporter = DMDBImporter(self.DMDBHost, self.DMDBPort, self.DMDBUser, self.DMDBPassword, self.DMDBSchema, self.DMDBMainKeyTable, self.DMDBDestinationTable, self.DMDBMappingTable)
                self.debug_stream('S3Importer.init_device() DMDBImporter object created')
                self.dMDBImporter.connect()
                self.debug_stream('S3Importer.init_device() DMDBImporter object connected successfully')
                self.debug_stream(f'#{self.MainKeyList}#')
                self.MainKeyList_vector = self.dMDBImporter.retrieveMainKeyList(self.MainKeyList)
                self.debug_stream('S3Importer.init_device() main key list retrieved')
                if self.DefaultMainKey:
                    self.m_DefaultMainKey = self.dMDBImporter.retrieveMainKey(self.DefaultMainKey)
                    self.debug_stream('S3Importer.init_device() defualt mainKey retrieved')
                self.dMDBImporter.disconnect()
                self.debug_stream('S3Importer.init_device() DMDBImporter object disconnected successfully')
                self.eventProcess = Device_init(self, self.conf, self.MainKeyList_vector, self.m_DefaultMainKey)
                self.debug_stream('S3Importer.init_device() Device_init object created')
                if self.AutoStart:
                    self.debug_stream('S3Importer.init_device() auto start enabled')
                    self.On()
            except Exception as ex:
                self.set_state(tango.DevState.FAULT)
                self.error_stream(f'S3Importer.init_device() {ex.args[0]}')
                self.set_status(f'{ex.args[0]}')
    
    def delete_device(self):
        '''
        Altered Tango delete_device method.\n
        Checks the state of the device and, if not OFF, calls the Off() method, then shuts down and deletes itself.
        '''
        self.info_stream(f"In delete_device() {datetime.datetime.now().isoformat(' ')}")
        if self.get_state() != tango.DevState.OFF:
            self.Off()
        super().delete_device()
        return

    def always_executed_hook(self) -> None:
        '''
        Tango always_executed_hook method.\n
        Checks the state of the device and, if not FAULT, sets state and status to be equal to the ones defined in the eventProcess.
        '''
        self.debug_stream("In always_excuted_hook()")
        super().always_executed_hook()
        if self.get_state() != tango.DevState.FAULT:
            if self.eventProcess:
                self.set_state(self.eventProcess.readState())
                self.set_status(self.eventProcess.readStatus())
    
    def read_RegularFileCounter(self) -> int:
        '''
        Returns the value of the internal counter for regular files.

        Returns
        -------
        attr_RegularFileCounter_read: int
            The value of the internal counter for regular files.
        '''
        self.debug_stream("In read_RegularFileCounter()")
        return self.attr_RegularFileCounter_read
    
    def read_WarningFileCounter(self) -> int:
        '''
        Returns the value of the internal counter for warnings.

        Returns
        -------
        attr_WarningFileCounter_read: int
            The value of the internal counter for warnings.
        '''
        self.debug_stream("In read_WarningFileCounter()")
        return self.attr_WarningFileCounter_read
    
    def read_ErrorFileCounter(self) -> int:
        '''
        Returns the value of the internal counter for errors.

        Returns
        -------
        attr_ErrorFileCounter_read: int
            The value of the internal counter for errors.
        '''
        self.debug_stream("In read_ErrorFileCounter()")
        return self.attr_ErrorFileCounter_read

    @command
    def On(self) -> None:
        '''
        TANGO command\n
        Activate importer.\n
        Sets the processGroup that manages the threads initialized in the eventProcess, the threading.Condition and the threading.Event necessary to stop the eventProcess and starts the evenThread.
        '''
        self.debug_stream("In On()")
        try:
            self.processGroup: list[mp.Process] = []
            self.processCondition = mp.Condition()
            self.processEvent = mp.Event()
            self.processEvent.clear()
            if self.eventProcess:
                self.eventProcess.start()
        except Exception as ex:
            self.set_state(tango.DevState.ALARM)
            error_str = f'S3Importer.On() {ex.args[0]}'
            self.set_status(error_str)
        except:
            self.set_state(tango.DevState.ALARM)
            self.set_status('S3Importer.On() unknown error')
    
    @command
    def Off(self) -> None:
        '''
        TANGO command\n
        Deactivate importer.\n
        Stops the eventProcess.
        '''
        self.debug_stream("In Off()")
        try:
            if self.eventProcess:
                self.eventProcess.stop()
                self.set_state(tango.DevState.OFF)
                self.set_status('Event thread not running')
        except Exception as ex:
            self.set_state(tango.DevState.ALARM)
            error_str = f'S3Importer.Off() {ex.args[0]}'
            self.set_status(error_str)
        except:
            self.set_state(tango.DevState.ALARM)
            self.set_status('S3Importer.Off() unknown error')
    
    @command
    def ResetCounter(self) -> None:
        '''
        TANGO command\n
        Resets all the internal counters for regular ingestion, warnings and errors.
        '''
        self.debug_stream("In ResetCounter()")
        # Reset regular file counter
        self.attr_RegularFileCounter_read = 0
        # Reset warning file counter
        self.attr_WarningFileCounter_read = 0
        # Reset error file counter
        self.attr_ErrorFileCounter_read = 0
    
    def incrementRegularCounter(self) -> None:
        '''
        Increment the value of attr_RegularFileCounter_read by 1.
        '''
        self.debug_stream("In incrementRegularCounter()")
        self.attr_RegularFileCounter_read += 1
    
    def incrementWarningCounter(self) -> None:
        '''
        Increment the value of attr_WarningFileCounter_read by 1.
        '''
        self.debug_stream("In incrementWarningCounter()")
        self.attr_WarningFileCounter_read += 1

    def incrementErrorCounter(self) -> None:
        '''
        Increment the value of attr_ErrorFileCounter_read by 1.
        '''
        self.debug_stream("In incrementErrorCounter()")
        self.attr_ErrorFileCounter_read += 1

    def create_inotify_mask(self, m_eventList: list[str]) -> int:
        '''
        Creates a decimal value of a bitmask representing the type of events to be monitored for.

        Parameters
        ----------
        m_eventList: list[str]
            List of events monitored.


        Returns
        -------
        iNotifyMask: int
            Decimal value of the bitmask created.
        '''
        self.debug_stream('In create_inotify_mask()')
        self.iNotifyMask = 0
        if not m_eventList:
            raise ValueError('S3Importer.create_inotify_mask() event list is empty')
        for i in m_eventList:
            event_stream = 'S3Importer.create_inotify_mask() '
            if i == 'IN_ACCESS':
                event_stream += 'IN_ACCESS event found'
                self.iNotifyMask |= inotify.constants.IN_ACCESS
            elif i == 'IN_MODIFY':
                event_stream += 'IN_MODIFY event found'
                self.iNotifyMask |= inotify.constants.IN_MODIFY
            elif i == 'IN_ATTRIB':
                event_stream += 'IN_ATTRIB event found'
                self.iNotifyMask |= inotify.constants.IN_ATTRIB
            elif i == 'IN_CLOSE_WRITE':
                event_stream += 'IN_CLOSE_WRITE event found'
                self.iNotifyMask |= inotify.constants.IN_CLOSE_WRITE
            elif i == 'IN_CLOSE_NOWRITE':
                event_stream += 'IN_CLOSE_NOWRITE event found'
                self.iNotifyMask |= inotify.constants.IN_CLOSE_NOWRITE
            elif i == 'IN_OPEN':
                event_stream += 'IN_OPEN event found'
                self.iNotifyMask |= inotify.constants.IN_OPEN
            elif i == 'IN_MOVED_FROM':
                event_stream += 'IN_MOVED_FROM event found'
                self.iNotifyMask |= inotify.constants.IN_MOVED_FROM
            elif i == 'IN_MOVED_TO':
                event_stream += 'IN_MOVED_TO event found'
                self.iNotifyMask |= inotify.constants.IN_MOVED_TO
            elif i == 'IN_DELETE':
                event_stream += 'IN_DELETE event found'
                self.iNotifyMask |= inotify.constants.IN_DELETE
            elif i == 'IN_DELETE_SELF':
                event_stream += 'IN_DELETE_SELF event found'
                self.iNotifyMask |= inotify.constants.IN_DELETE_SELF
            elif i == 'IN_CLOSE':
                event_stream += 'IN_CLOSE event found'
                self.iNotifyMask |= inotify.constants.IN_CLOSE
            elif i == 'IN_MOVE':
                event_stream += 'IN_MOVE event found'
                self.iNotifyMask |= inotify.constants.IN_MOVE
            elif i == 'IN_ALL_EVENTS':
                event_stream += 'IN_ALL_EVENTS event found'
                self.iNotifyMask |= inotify.constants.IN_ALL_EVENTS
            else:
                raise ValueError(f'S3Importer.create_inotify_mask() string \'{i}\' is invalid inotify event')
            self.debug_stream(event_stream)
        return self.iNotifyMask

def main() -> None:
    '''Main method. Runs the TANGO device server process.'''
    run((S3Importer,))

if __name__ == "__main__":
    main()
