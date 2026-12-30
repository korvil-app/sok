#!/usr/bin/env python3
"""S.O.K analise-sistema buscar-em-tudo: versao Python da funcao, PC/servidor."""
import json,datetime
def executar(entrada=""):
 return {"ok":True,"dona":"S.O.K","categoria":"analise-sistema","funcao":"buscar-em-tudo","resultado":"buscar-em-tudo: "+str(entrada),"quando":datetime.datetime.now().isoformat()}
if __name__=="__main__": print(json.dumps(executar("teste"),ensure_ascii=False))
