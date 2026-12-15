"""Agro360: export the original district-yield Ridge model and verify CPU parity.
Run from the Agro360 project directory using its existing virtual environment.
The default dataset is the cleaned DES APY Erode Maize Kharif report (19 rows).
"""
import csv
import io
import json
import math
from pathlib import Path
import numpy as np
from sklearn.linear_model import Ridge

DATA = '''\
State,District,Crop,Season,Crop_Year,Area,Production
Tamil Nadu,Erode,Maize,Kharif,1998-1999,4383,10006
Tamil Nadu,Erode,Maize,Kharif,1999-2000,4566,10444
Tamil Nadu,Erode,Maize,Kharif,2000-2001,6391,14618
Tamil Nadu,Erode,Maize,Kharif,2002-2003,7354,16806
Tamil Nadu,Erode,Maize,Kharif,2003-2004,10495,23991
Tamil Nadu,Erode,Maize,Kharif,2004-2005,15759,36028
Tamil Nadu,Erode,Maize,Kharif,2010-2011,12575,74744
Tamil Nadu,Erode,Maize,Kharif,2011-2012,12126,68958
Tamil Nadu,Erode,Maize,Kharif,2012-2013,13955,64089
Tamil Nadu,Erode,Maize,Kharif,2013-2014,17068,105065
Tamil Nadu,Erode,Maize,Kharif,2014-2015,16734,110009
Tamil Nadu,Erode,Maize,Kharif,2015-2016,16077,117973
Tamil Nadu,Erode,Maize,Kharif,2016-2017,13596,48098
Tamil Nadu,Erode,Maize,Kharif,2017-2018,11636,77438
Tamil Nadu,Erode,Maize,Kharif,2018-2019,11001,92629
Tamil Nadu,Erode,Maize,Kharif,2019-2020,10459,83237
Tamil Nadu,Erode,Maize,Kharif,2020-2021,12227,120693
Tamil Nadu,Erode,Maize,Kharif,2021-2022,12399,115972
Tamil Nadu,Erode,Maize,Kharif,2022-2023,12842,105958
'''

def fit_models():
    rows = sorted((int(r['Crop_Year'][:4]), float(r['Production'])*1000/float(r['Area'])*.40468564224) for r in csv.DictReader(io.StringIO(DATA)))
    years = np.array([r[0] for r in rows]); y = np.array([r[1] for r in rows]); x = (years-years[0]).reshape(-1, 1)
    split = len(y)-max(2, math.ceil(len(y)*.25))
    holdout = Ridge(alpha=5).fit(x[:split], y[:split])
    final = Ridge(alpha=5).fit(x,y)
    return years, x, y, split, holdout, final

def main():
    import onnx
    from onnx import helper, TensorProto, numpy_helper
    import onnxruntime as ort
    years,x,y,split,holdout,final = fit_models()
    out = Path('artifacts'); out.mkdir(exist_ok=True)
    def export(model, name):
        W=np.asarray(model.coef_,dtype=np.float32).reshape(1,1)
        B=np.asarray([model.intercept_],dtype=np.float32)
        graph=helper.make_graph([helper.make_node('MatMul',['features','W'],['linear']),helper.make_node('Add',['linear','B'],['raw_yield']),helper.make_node('Relu',['raw_yield'],['yield_kg_acre'])],name,[helper.make_tensor_value_info('features',TensorProto.FLOAT,[1,1])],[helper.make_tensor_value_info('yield_kg_acre',TensorProto.FLOAT,[1,1])],[numpy_helper.from_array(W,'W'),numpy_helper.from_array(B,'B')])
        m=helper.make_model(graph,opset_imports=[helper.make_opsetid('',13)],producer_name='Agro360 AI');m.ir_version=8
        onnx.checker.check_model(m); path=out/(name+'.onnx');onnx.save(m,path)
        session=ort.InferenceSession(str(path),providers=['CPUExecutionProvider'])
        return path,session
    def run(session,inputs):
        return np.array([session.run(None,{'features':np.asarray(row,dtype=np.float32).reshape(1,1)})[0].item() for row in inputs])
    hp,hs=export(holdout,'maize_yield_holdout'); fp,fs=export(final,'maize_yield_ridge')
    actual=run(hs,x[split:]);expected=np.maximum(0,holdout.predict(x[split:]));diff=float(np.max(abs(actual-expected)))
    next_year=int(years[-1]+1); nx=np.array([[next_year-int(years[0])]])
    fpred=float(run(fs,nx)[0]); fexpected=float(np.maximum(0,final.predict(nx))[0]); fdiff=abs(fpred-fexpected)
    if max(diff,fdiff)>=.01: raise RuntimeError('ONNX parity check failed')
    evidence={'source':'DES APY Erode Maize Kharif, user-supplied report; cleaned 19 records','feature':'crop start year minus 1998','training_records':split,'holdout_records':len(y)-split,'holdout_years':years[split:].tolist(),'holdout_model':str(hp),'refit_model':str(fp),'holdout_MAE_sklearn_kg_acre':float(np.mean(abs(expected-y[split:]))),'holdout_MAE_onnx_cpu_kg_acre':float(np.mean(abs(actual-y[split:]))),'baseline_MAE_kg_acre':float(np.mean(abs(y[split:]-y[split-1]))),'max_holdout_parity_error_kg_acre':diff,'historical_next_year':next_year,'next_year_sklearn_kg_acre':fexpected,'next_year_onnx_cpu_kg_acre':fpred,'next_year_parity_error_kg_acre':fdiff,'npu_verified':False,'note':'District historical projection, not current farm yield. Holdout model excludes test years; refit model uses all records.'}
    (out/'maize_yield_report.json').write_text(json.dumps(evidence,indent=2))
    # Retain the actual chronological holdout inputs and expected outputs for cloud inference.
    np.savez(out/'maize_yield_holdout_inputs.npz',features=x[split:].astype(np.float32),actual=y[split:],expected=expected,years=years[split:])
    print(json.dumps(evidence,indent=2)); print('CPU ONNX parity PASSED. NPU verification is separate.')
if __name__=='__main__': main()
