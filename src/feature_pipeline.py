"""Reusable stateless causal pipeline with identical training/inference input builders."""
from pathlib import Path
import pandas as pd
import yaml
from .preprocessing import preprocess
from .stockout_handler import handle_stockouts
from .features import build_features
from .targets import attach_targets, prediction_inputs


class FeaturePipeline:
    """No full-fold imputer/scaler is fit; every statistic is recomputed as of origin."""
    def __init__(self, config=None):
        if config is None:
            config = yaml.safe_load((Path(__file__).resolve().parents[1]/'configs/features.yaml').read_text(encoding='utf-8'))
        self.config = dict(config)

    def processed(self, data, origin, flags_available_through=None):
        """Return raw and derived values with causal provenance indicators."""
        return handle_stockouts(preprocess(data, origin, flags_available_through),
                                self.config.get('method','raw'), self.config.get('imputation_window',13),
                                self.config.get('stockout_weight',.25))

    def inference(self, data, origin, flags_available_through=None):
        """Only known history and calendar enter prediction inputs."""
        p = self.processed(data, origin, flags_available_through)
        return prediction_inputs(build_features(p, origin, self.config))

    def training(self, data, origins, training_cutoff, flags_available_through=None):
        """Build each origin through inference, then join labels only within fit cutoff."""
        cutoff = pd.Timestamp(training_cutoff)
        if any(pd.Timestamp(o) > cutoff for o in origins):
            raise ValueError('Training origin exceeds cutoff')
        labels = self.processed(data, cutoff, flags_available_through)
        chunks = []
        for origin in origins:
            inputs = self.inference(data, origin, flags_available_through)
            # attach_targets expands H1–H3 itself; calendar columns come from inference.
            base = inputs.loc[inputs.horizon.eq(1)].drop(columns=['horizon','target_week','target_iso_week','target_year','week_sin','week_cos'])
            targets = attach_targets(base, labels, cutoff)
            keys = ['Store','Product','forecast_origin','horizon','target_week']
            chunks.append(inputs.merge(targets[keys+['target_observed','target_proxy','sample_weight','target_scaled']], on=keys, how='inner', validate='one_to_one'))
        return pd.concat(chunks, ignore_index=True) if chunks else pd.DataFrame()
