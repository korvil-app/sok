#!/usr/bin/env python3
"""S.O.K sincronizacao sincronizar-metadados: versao Python da funcao, PC/servidor."""
import json,datetime
def executar(entrada=""):
 return {"ok":True,"dona":"S.O.K","categoria":"sincronizacao","funcao":"sincronizar-metadados","resultado":"sincronizar-metadados: "+str(entrada),"quando":datetime.datetime.now().isoformat()}
if __name__=="__main__": print(json.dumps(executar("teste"),ensure_ascii=False))
