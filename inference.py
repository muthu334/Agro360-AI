"""Optional local ONNX CPU inference for fitted Ridge models, with checked fallback.
Cloud QNN results are evidence, not a claim of local NPU execution.
"""
import numpy as np

class RidgeRunner:
    def __init__(self, model, nonnegative=False):
        self.model = model
        self.nonnegative = nonnegative
        self.session = None
        self.backend = 'scikit-learn CPU (ONNX unavailable)'
        self.max_difference = None
        try:
            import onnx
            from onnx import helper, TensorProto, numpy_helper
            import onnxruntime as ort
            w = np.asarray(model.coef_, dtype=np.float32).reshape(-1,1)
            b = np.asarray([model.intercept_], dtype=np.float32)
            nodes = [helper.make_node('MatMul',['features','W'],['linear']),helper.make_node('Add',['linear','B'],['raw' if nonnegative else 'prediction'])]
            if nonnegative: nodes.append(helper.make_node('Relu',['raw'],['prediction']))
            graph = helper.make_graph(nodes,'Agro360Ridge',[helper.make_tensor_value_info('features',TensorProto.FLOAT,[1,len(w)])],[helper.make_tensor_value_info('prediction',TensorProto.FLOAT,[1,1])],[numpy_helper.from_array(w,'W'),numpy_helper.from_array(b,'B')])
            proto = helper.make_model(graph,opset_imports=[helper.make_opsetid('',13)],producer_name='Agro360 AI'); proto.ir_version=8
            onnx.checker.check_model(proto)
            options=ort.SessionOptions(); options.intra_op_num_threads=1; options.inter_op_num_threads=1
            self.session = ort.InferenceSession(proto.SerializeToString(),sess_options=options,providers=['CPUExecutionProvider'])
            self.backend = 'ONNX Runtime CPU (parity checked)'
        except ImportError:
            pass
        except Exception:
            self.backend = 'scikit-learn CPU (ONNX initialization failed)'
    def predict(self, features):
        x=np.asarray(features,dtype=float)
        expected=np.asarray(self.model.predict(x),dtype=float).reshape(-1)
        if self.nonnegative: expected=np.maximum(0,expected)
        if self.session is None: return expected
        try:
            actual=np.array([self.session.run(None,{'features':row.astype(np.float32).reshape(1,-1)})[0].item() for row in x])
            diff=float(np.max(np.abs(actual-expected)))
            # Absolute floor plus small relative tolerance for large values.
            if not np.all(np.isfinite(actual)) or not np.allclose(actual,expected,rtol=1e-6,atol=.001):
                raise ValueError('ONNX parity tolerance exceeded')
            self.max_difference=max(self.max_difference or 0,diff)
            return actual
        except Exception:
            self.session=None; self.backend='scikit-learn CPU (ONNX inference/parity fallback)'
            return expected
    def report(self):
        return {'backend':self.backend,'max_difference':self.max_difference}
