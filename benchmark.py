"""Reproduce real-data holdout; compare with recorded Qualcomm cloud outputs."""
from pathlib import Path
import numpy as np
import decision
from export_maize_onnx import fit_models
from inference import RidgeRunner
ROOT=Path(__file__).resolve().parent

def replay(_=None):
    years,x,y,split,holdout,final=fit_models()
    runner=RidgeRunner(holdout,nonnegative=True)
    cpu=runner.predict(x[split:])
    # Transcribed from user-provided AI Hub output, job jpejvl8v5, 2026-12-15.
    npu=np.array([2736.0002,2838.0002,2938.0002,3040.0002,3140.0002])
    base=float(np.mean(abs(y[split:]-y[split-1])))
    data=dict(source='DES APY, Erode Maize Kharif, user-supplied report',state='Tamil Nadu',district='Erode',crop='Maize',season='Kharif',csv=(ROOT/'evidence/erode_maize_kharif.csv').read_text())
    result=decision.yield_history(data)
    return {'yield':result,'runtime':runner.report(),'rows':[{'year':int(a),'actual':round(float(b),2),'local':round(float(c),2),'cloud_npu':round(float(d),4)} for a,b,c,d in zip(years[split:],y[split:],cpu,npu)],'local_mae':float(np.mean(abs(cpu-y[split:]))),'npu_mae':float(np.mean(abs(npu-y[split:]))),'baseline_mae':base,'max_cpu_npu_difference':float(np.max(abs(cpu-npu))),'error_reduction_pct':100*(1-float(np.mean(abs(npu-y[split:])))/base),'note':'NPU values are recorded cloud results, not live NPU inference. The input is crop start year minus 1998. Five historical holdout records, no individual farm validation. No CPU-to-NPU speedup established.'}

def snapshot(_=None):
    return decision.mandi(dict(source='AGMARKNET, user-downloaded 15 Dec 2026 snapshot',state='Tamil Nadu',district='Erode',market='Sathiyamagalam(Uzhavar Sandhai )',crop='Tomato',variety='Local',grade='Local',unit='quintal',csv=(ROOT/'evidence/tamil_nadu_mandi_2026-12-15.csv').read_text(),horizon=7))
