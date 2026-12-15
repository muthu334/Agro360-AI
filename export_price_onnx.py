"""Optional ONNX export + actual inference parity check. Main app stays CPU sklearn."""
import argparse, math, time, json
from pathlib import Path
import numpy as np
from sklearn.linear_model import Ridge
import engine

def main():
 p=argparse.ArgumentParser();p.add_argument('--crop',choices=engine.CROPS,default='Tomato');p.add_argument('--csv',type=Path);p.add_argument('--out',type=Path,default=Path('artifacts'));p.add_argument('--qnn',action='store_true');a=p.parse_args()
 try:
  import onnx
  from onnx import helper, TensorProto, numpy_helper
  import onnxruntime as ort
 except ImportError:raise SystemExit('Optional packages required: python -m pip install onnx onnxruntime. See SNAPDRAGON.md.')
 seq=engine.parse_prices(a.csv.read_text(encoding='utf-8-sig')) if a.csv else engine.demo_prices(a.crop)
 values=np.array([v for _,v in seq]);X=np.array([[*values[i-7:i],math.sin(i*2*math.pi/7),math.cos(i*2*math.pi/7)] for i in range(7,len(values))],dtype=np.float32);y=values[7:];split=int(len(X)*.8);model=Ridge(alpha=10).fit(X[:split],y[:split]); W=np.asarray(model.coef_,dtype=np.float32).reshape(9,1); B=np.asarray([model.intercept_],dtype=np.float32)
 graph=helper.make_graph([helper.make_node('MatMul',['features','W'],['linear']),helper.make_node('Add',['linear','B'],['price'])],'Agro360RidgePrice',[helper.make_tensor_value_info('features',TensorProto.FLOAT,[1,9])],[helper.make_tensor_value_info('price',TensorProto.FLOAT,[1,1])],[numpy_helper.from_array(W,'W'),numpy_helper.from_array(B,'B')]);m=helper.make_model(graph,opset_imports=[helper.make_opsetid('',13)],producer_name='Agro360 AI');m.ir_version=8;onnx.checker.check_model(m);a.out.mkdir(exist_ok=True,parents=True);f=a.out/'price_ridge.onnx';onnx.save(m,f)
 result={'source':'User-imported CSV' if a.csv else 'Synthetic demo prices','crop':a.crop,'model':str(f),'available_providers':ort.get_available_providers(),'npu_verified':False}
 def test(session):
  def run(x):return float(session.run(None,{'features':x.reshape(1,9)})[0].item())
  actual=np.array([run(x) for x in X[split:]]);expected=model.predict(X[split:]);diff=float(np.max(abs(actual-expected)));assert diff<.001, f'Parity error {diff}'
  for _ in range(10):run(X[-1]);
  t=time.perf_counter();
  for _ in range(100):run(X[-1]);
  return {'max_absolute_difference':diff,'holdout_MAE':float(np.mean(abs(actual-y[split:]))),'mean_ms_100_runs':(time.perf_counter()-t)*10,'providers':session.get_providers()}
 result['cpu']=test(ort.InferenceSession(str(f),providers=['CPUExecutionProvider']))
 if a.qnn:
  # Strict test: reject fallback, no claim if runtime/provider/float model unsupported.
  try:
   if 'QNNExecutionProvider' not in ort.get_available_providers():raise RuntimeError('QNN provider unavailable in installed runtime')
   opts=ort.SessionOptions();opts.add_session_config_entry('session.disable_cpu_ep_fallback','1');opts.enable_profiling=True
   q=ort.InferenceSession(str(f),sess_options=opts,providers=[('QNNExecutionProvider',{'backend_path':'QnnHtp.dll'})]);q.disable_fallback();report=test(q);profile=Path(q.end_profiling());events=json.loads(profile.read_text());nodes=[e for e in events if e.get('cat')=='Node' and e.get('args',{}).get('provider')];providers={e['args']['provider'] for e in nodes};report['profile_providers']=sorted(providers);report['profile']=str(profile);result['qnn']=report;result['npu_verified']=providers=={'QNNExecutionProvider'}
  except Exception as e:result['qnn_error']=str(e)
 (a.out/'onnx_report.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2));print('No NPU claim unless strict QNN HTP test passes with profiling evidence.')
if __name__=='__main__':main()
