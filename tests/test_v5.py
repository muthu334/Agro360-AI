import unittest, pathlib, sys, numpy as np, importlib.util
from unittest.mock import patch
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import benchmark, engine
from inference import RidgeRunner
from sklearn.linear_model import Ridge
class V5Tests(unittest.TestCase):
 def test_historical_replay(self):
  x=benchmark.replay(); self.assertEqual(len(x['rows']),5); self.assertEqual(x['yield']['estimate'],3671.44); self.assertAlmostEqual(x['local_mae'],611.06,places=2);self.assertAlmostEqual(x['npu_mae'],610.99,places=2);self.assertLess(x['max_cpu_npu_difference'],1)
 def test_snapshot(self):
  x=benchmark.snapshot();self.assertEqual(x['latest_price'],27.5);self.assertEqual(x['rows'],1);self.assertNotIn('forecast',x)
 def test_fallback(self):
  model=Ridge().fit([[0],[1],[2]],[5,7,9]); r=RidgeRunner(model);r.session=None;self.assertTrue(np.allclose(r.predict([[1],[3]]),model.predict([[1],[3]])))
 def test_bad_onnx_output_fallback(self):
  class BadSession:
   def run(self,*args):return [np.array([[999999.]])]
  model=Ridge().fit([[0],[1],[2]],[5,7,9]);r=RidgeRunner(model);r.session=BadSession();self.assertTrue(np.allclose(r.predict([[1]]),model.predict([[1]])));self.assertIn('fallback',r.backend)
 @unittest.skipUnless(importlib.util.find_spec('onnx') and importlib.util.find_spec('onnxruntime'),'ONNX packages not available')
 def test_onnx_actual(self):
  for n in (1,9):
   x=np.arange(30*n).reshape(30,n)/100; model=Ridge().fit(x,np.arange(30)*10.); r=RidgeRunner(model,nonnegative=n==1); y=r.predict(x[-5:]);self.assertIn('ONNX Runtime CPU',r.backend);self.assertTrue(np.allclose(y,model.predict(x[-5:]),rtol=1e-6,atol=.001))
 def test_forecast_runtime(self):
  x=engine.forecast({'crop':'Tomato','horizon':7});self.assertIn('backend',x['inference']['holdout']);self.assertEqual(len(x['forecast']),7)
if __name__=='__main__':unittest.main()
