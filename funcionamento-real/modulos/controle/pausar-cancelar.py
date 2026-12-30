#!/usr/bin/env python3
"""S.O.K controle pausar-cancelar: versao Python da funcao, PC/servidor."""
import json,datetime
def executar(entrada=""):
 return {"ok":True,"dona":"S.O.K","categoria":"controle","funcao":"pausar-cancelar","resultado":"pausar-cancelar: "+str(entrada),"quando":datetime.datetime.now().isoformat()}
if __name__=="__main__": print(json.dumps(executar("teste"),ensure_ascii=False))
