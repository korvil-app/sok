#!/usr/bin/env python3
"""S.O.K atualizacao atualizar-por-cima: versao Python da funcao, PC/servidor."""
import json,datetime
def executar(entrada=""):
 return {"ok":True,"dona":"S.O.K","categoria":"atualizacao","funcao":"atualizar-por-cima","resultado":"atualizar-por-cima: "+str(entrada),"quando":datetime.datetime.now().isoformat()}
if __name__=="__main__": print(json.dumps(executar("teste"),ensure_ascii=False))
