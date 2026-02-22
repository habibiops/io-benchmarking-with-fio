import json
import itertools
from pathlib import Path

CONFIG_FILE = "config/config.json"
FIO_JSON_RESULTS = "./fio_results"
COMMANDS_OUTPUT = "./fio_commands.sh"


def load_config(path):
    with open(path, "r") as f:
        return json.load(f)


def generate_fio_commands(cfg):
    combinations = itertools.product(
        cfg["volumes"],
        cfg["ioengines"],
        cfg["blocksize"],
        cfg["numjobs"],
        cfg["iodepths"],
        cfg["rw"],
        cfg["runtime"],
        cfg["direct"]
    )

    commands = []
    names = []
    # unpack in the same order as defined in the itertools.product
    for volume, ioengine, blocksize, numjobs, iodepth, rw, runtime, direct in combinations:
        direct_name = "direct" if direct == 1 else "non-direct"
        # construct the filename in a parseable manner
        name = f"{rw}_{direct_name}_{blocksize}_{numjobs}job_{iodepth}depth"
        cmd = (
            "sudo fio "
            f"--name=name "
            f"--filename={volume} "
            f"--ioengine={ioengine} "
            f"--bs={blocksize} "
            f"--numjobs={numjobs} "
            f"--iodepth={iodepth} "
            f"--rw={rw} "
            f"--direct={direct} "
            f"--ramp_time={cfg['ramp_time']} "
            f"--runtime={runtime} "
            f"--time_based "
            f"--output-format=json "
            f"> {name}.json"
        )
        commands.append(cmd)
        names.append(name)

    return commands


def main():
    config = load_config(CONFIG_FILE)
    commands = generate_fio_commands(config)

    with open(COMMANDS_OUTPUT, "w") as f:
        # add the shell header line
        f.write("#!/bin/bash\n")
        for cmd in commands:
            f.write(f"{cmd}\n\n")

    print(f"\nGenerated {len(commands)} fio commands")


if __name__ == "__main__":
    main()
