from flask import Blueprint, flash, g, redirect, render_template, request, url_for, jsonify, current_app
from werkzeug.exceptions import abort
from rucio.client.downloadclient import DownloadClient
from rucio.client.uploadclient import UploadClient
from rucio.client import Client
from pathlib import Path
import h5py as h5
import hashlib, datetime, os, time

gm = Blueprint('gaiamerger', __name__)

@gm.route('/gaiaMerger', methods=['POST'])
def process_files():
    try:
        data = request.get_json()
        files = data['data']
        mergetype = data['type']

        dclient = DownloadClient()
        uclient = UploadClient()
        n = 0
        while True:
            ds = defaultStem = f'gaia_merger_{n}'
            de = defaultExtension = '.h5'
            outPath = Path(current_app.config['UPLOAD_FOLDER']).joinpath(ds + de)
            if outPath.exists():
                n += 1
            else:
                break
        outPath.touch()

        for ind in range(len(files)):
            done = False
            while not done:
                try:
                    if Path(f'/path/to/tmp/{files[ind]["didName"]}').exists() and Path(f'/path/to/tmp/{files[ind]["didName"]}').is_file():
                        files[ind]['path'] = Path(f'/path/to/tmp/{files[ind]["didName"]}')
                        done = True
                    else:
                        files[ind]['path'] = Path(dclient.download_dids(items=[{'did': f'test:{files[ind]["didName"]}'}])[0]['dest_file_paths'][0])
                        done = True
                except Exception as e:
                    print(f'Error: {e}')
                    return jsonify({'error': str(e)}), 500

        match mergetype:
            case 'sources':
                for ind in range(len(files)):
                    with h5.File(files[ind]['path']) as infile:
                        if int(files[ind]['sourceId']) == infile[files[ind]['keyName']].attrs['SourceId']:
                            with h5.File(outPath,'a') as ofile:
                                    infile.copy(infile[files[ind]['keyName']],ofile,name=f'CompleteSource_{files[ind]["sourceId"]}')
            case 'transits':
                for ind in range(len(files)):
                    with h5.File(files[ind]['path']) as infile:
                        if int(files[ind]['transitId']) == infile[files[ind]['keyName']].attrs['TransitId']:
                            with h5.File(outPath,'a') as ofile:
                                    infile.copy(infile[files[ind]['keyName']],ofile,name=f'AstroElementary_{files[ind]["transitId"]}')
            case 'both':
                sources = []
                transits = []
                for ind in range(len(files)):
                    if 'transitId' in list(files[ind].keys()):
                        transits.append(files[ind])
                    else:
                        sources.append(files[ind])
                for ind in range(len(sources)):
                    with h5.File(sources[ind]['path']) as infile:
                        if int(sources[ind]['sourceId']) == infile[sources[ind]['keyName']].attrs['SourceId']:
                            with h5.File(outPath,'a') as ofile:
                                ofile.create_group(f"Merged_{sources[ind]['sourceId']}")
                                infile.copy(infile[sources[ind]['keyName']],ofile[f"Merged_{sources[ind]['sourceId']}"],name=f'CompleteSource_{sources[ind]["sourceId"]}')
                for ind in range(len(transits)):
                    with h5.File(transits[ind]['path']) as infile:
                        if int(transits[ind]['transitId']) == infile[transits[ind]['keyName']].attrs['TransitId']:
                            with h5.File(outPath,'a') as ofile:
                                infile.copy(infile[transits[ind]['keyName']],ofile[f'Merged_{transits[ind]["sourceId"]}'],name=f'AstroElementary_{transits[ind]["transitId"]}')

        checksum = hashlib.file_digest(open(outPath, 'rb'), 'md5').hexdigest()
        ora = datetime.datetime.timestamp(datetime.datetime.now())
        did_name = f'gaia_merger_{checksum}_{ora}.h5'
        items = [{'path': outPath,
                  'did_scope': 'Rucio_scope',
                  'did_name': did_name,
                  'rse': 'Rucio_RSE',
                  'register_after_upload': True,
                  'lifetime': 604800}]
        
        tstart = time.time()
        while True:
            try:
                out = uclient.upload(items)
                if out == 0:
                    break
            except Exception as e:
                if time.time()-tstart>300:
                    raise e

        if out == 0:
            os.remove(outPath)
            for ind in range(len(files)):
                if files[ind]['path'].exists():
                    os.remove(files[ind]['path'])

        return jsonify(did_name), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 400