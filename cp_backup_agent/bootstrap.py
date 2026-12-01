"""Public launcher: verifies both private binaries before loading the motor."""
import asyncio,os
from pathlib import Path
from public_client.backup_loader147 import Namespace,package_folder
PUBLIC_KEY='335e4e4795fc6abeb24e088e701f2939280f9f9736d92ed1d5580aef99d9215e'
root=Path('/homeassistant/.storage/cloudpelizzon_compiled627')
os.environ['CP_COMPILED_HOME627']=str(root)
os.environ['CP_BACKUP_CLOCK']='/data/clock-backup147.sqlite3'
namespace=Namespace(package_folder(root,public_key=PUBLIC_KEY),sku='CP-BACKUP',public_key=PUBLIC_KEY,state_root=root,entry='cp_backup_motor147',observe_only=True)
asyncio.run(namespace.module.main())
