#!/usr/bin/env python3
"""S.O.K sincronizacao restaurar-backup: versao Python da funcao, PC/servidor."""
import json,datetime
def executar(entrada=""):
 return {"ok":True,"dona":"S.O.K","categoria":"sincronizacao","funcao":"restaurar-backup","resultado":"restaurar-backup: "+str(entrada),"quando":datetime.datetime.now().isoformat()}
if __name__=="__main__": print(json.dumps(executar("teste"),ensure_ascii=False))
