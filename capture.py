#!/usr/bin/env python3
import argparse
import brainflow
import os
import time

from core import Board
from core import Display
from core import lsl
from core import Store
from session import TextSession

def main():
    callbacks = []
    streamer_params = None

    parser = argparse.ArgumentParser()
    parser.add_argument('--timeout', type=int, help='timeout for device discovery or connection', required=False, default=0)
    parser.add_argument('--ip-port', type=int, help  = 'ip port', required = False, default = '16571')
    parser.add_argument('--ip-protocol', type=int, help  = 'ip protocol, check IpProtocolType enum', required = False, default = 0)
    parser.add_argument('--ip-address', type=str, help  = 'ip address', required = False, default = '224.0.0.2')
    parser.add_argument('--serial-port', type=str, help  = 'serial port', required = False, default = '/dev/ttyUSB0')
    parser.add_argument('--mac-address', type=str, help  = 'mac address', required = False, default = '')
    parser.add_argument('--other-info', type=str, help  = 'other info',
                        required=False, default=str(brainflow.BoardIds.CYTON_DAISY_BOARD.value))
    parser.add_argument('--streamer-params', type=str, help  = 'streamer params', required = False, default = '')
    parser.add_argument('--serial-number', type=str, help  = 'serial number', required = False, default = '')
    parser.add_argument('--board-id', type=int, help='board id, check docs to get a list of supported boards',
                        required=False, default=str(brainflow.BoardIds.CYTON_DAISY_BOARD.value))
    parser.add_argument('--file', type = str, help  = 'file', required = False, default = '')

    parser.add_argument('--display', action='store_true')
    parser.add_argument('--lsl', action='store_true')
    parser.add_argument('--predict', action='store_true')
    parser.add_argument('--store', action='store_true')
    parser.add_argument('--simulate', action='store_true')
    parser.add_argument('--session', type=str, required = False, nargs='?', const='text', default = '')
    parser.add_argument('--stream', action='store_true')
    args = parser.parse_args()

    params = brainflow.BrainFlowInputParams ()
    params.ip_port = args.ip_port
    params.serial_port = args.serial_port
    params.mac_address = args.mac_address
    params.other_info = args.other_info
    params.serial_number = args.serial_number
    params.ip_address = args.ip_address
    params.ip_protocol = args.ip_protocol
    params.timeout = args.timeout
    params.file = args.file

    if args.simulate:
        master_board_id = brainflow.BoardIds.SYNTHETIC_BOARD.value
    else:
        master_board_id = args.board_id

    if master_board_id == brainflow.BoardIds.STREAMING_BOARD.value:
        board_id = int(args.other_info)
    elif master_board_id == brainflow.BoardIds.PLAYBACK_FILE_BOARD.value:
        board_id = int(args.other_info)
    else:
        board_id = master_board_id

    board = Board(master_board_id, params)

    if args.display:
        display = Display(board_id, args.predict)
        callbacks.append(display.callback)

    if args.session == "text":
        session = TextSession(board_id)
        board.set_log_file(os.path.join(session.session_directory, session.session_name + "-brainflow.log"))
        board.set_log_level(brainflow.board_shim.LogLevels.LEVEL_DEBUG.value)
        callbacks.append(session.callback)

    if args.lsl:
        lslstreamer = lsl.Streamer(name='openbci', channel_count=31, channel_format='float32',
                                   nominal_srate=board.get_sampling_rate(board_id))
        callbacks.append(lslstreamer.stream)

    if args.store:
        store = Store('data/' + time.strftime("%Y%m%d-%H%M%S", time.gmtime()) + '.csv.gz')
        callbacks.append(store.callback)

    if args.streamer_params != '':
        streamer_params = args.streamer_params
    elif args.stream:
        streamer_params = 'streaming_board://224.0.0.2:16571'

    board.start(callbacks, streamer_params)

if __name__ == "__main__":
    main()
