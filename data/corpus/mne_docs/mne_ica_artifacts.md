# MNE-Python 1.13.2 ICA & Artifact Removal API Reference

Source: Installed `mne` package v1.13.2 docstrings.

## mne.preprocessing.ICA

```python
mne.preprocessing.ICA(n_components=None, *, noise_cov=None, rng=None, random_state=None, method='fastica', fit_params=None, max_iter='auto', allow_ref_meg=False, verbose=None)
```

Data decomposition using Independent Component Analysis (ICA).

This object estimates independent components from :class:`mne.io.Raw`,
:class:`mne.Epochs`, or :class:`mne.Evoked` objects. Components can
optionally be removed (for artifact repair) prior to signal reconstruction.

.. warning:: ICA is sensitive to low-frequency drifts and therefore
             requires the data to be high-pass filtered prior to fitting.
             Typically, a cutoff frequency of 1 Hz is recommended.

Parameters
----------
n_components : int | float | None
    Number of principal components (from the pre-whitening PCA step) that
    are passed to the ICA algorithm during fitting:

    - :class:`int`
        Must be greater than 1 and less than or equal to the number of
        channels.
    - :class:`float` between 0 and 1 (exclusive)
        Will select the smallest number of components required to explain
        the cumulative variance of the data greater than ``n_components``.
        Consider this hypothetical example: we have 3 components, the first
        explaining 70%, the second 20%, and the third the remaining 10%
        of the variance. Passing 0.8 here (corresponding to 80% of
        explained variance) would yield the first two components,
        explaining 90% of the variance: only by using both components the
        requested threshold of 80% explained variance can be exceeded. The
        third component, on the other hand, would be excluded.
    - ``None``
        ``0.999999`` will be used. This is done to avoid numerical
        stability problems when whitening, particularly when working with
        rank-deficient data.

    Defaults to ``None``. The actual number used when executing the
    :meth:`ICA.fit` method will be stored in the attribute
    ``n_components_`` (note the trailing underscore).

    .. versionchanged:: 0.22
       For a :class:`python:float`, the number of components will account
       for *greater than* the given variance level instead of *less than or
       equal to* it. The default (None) will also take into account the
       rank deficiency of the data.
noise_cov : None | instance of Covariance
    Noise covariance used for pre-whitening. If None (default), channels
    are scaled to unit variance ("z-standardized") as a group by channel
    type prior to the whitening by PCA.

rng : None | int | instance of ~numpy.random.Generator | ~numpy.random.RandomState
    The random number generator (RNG). If ``None`` (default), a new
    :class:`numpy.random.Generator` seeded from entropy is used. Pass an int or
    a :class:`numpy.random.Generator` for reproducible results, or a legacy
    :class:`~numpy.random.RandomState` to control the random-number stream or
    for interoperability with third-party code such as scikit-learn that does
    not accept generators. An integer seed uses
    :func:`numpy.random.default_rng` and therefore produces a different stream
    than the same integer passed to a legacy ``random_state`` or ``seed``
    parameter.

    .. versionadded:: 1.13

random_state : None | int | instance of ~numpy.random.RandomState
    Supported for compatibility. New code should use ``rng``. If ``None``,
    NumPy's global :class:`~numpy.random.RandomState` is used.
method : 'fastica' | 'infomax' | 'jamica' | 'picard'
    The ICA method to use in the fit method. Use the ``fit_params`` argument
    to set additional parameters. Specifically, if you want Extended
    Infomax, set ``method='infomax'`` and ``fit_params=dict(extended=True)``
    (this also works for ``method='picard'``). Defaults to ``'fastica'``.
    ``method='jamica'`` fits a single ICA model. For multi-model adaptive
    mixture ICA and other advanced functionality, use the
    `jamica package <https://snesmaeili.github.io/jamica/>`__ directly. For
    reference, see :footcite:`Hyvarinen1999,BellSejnowski1995,LeeEtAl1999,AblinEtAl2018,PalmerEtAl2011`.
fit_params : dict | None
    Additional parameters passed to the ICA estimator as specified by
    ``method``. Allowed entries are determined by the various algorithm
    implementations: see :class:`~sklearn.decomposition.FastICA`,
    :func:`~picard.picard`, :func:`~mne.preprocessing.infomax`, and the
    ``jamica.amica`` function from the ``jamica`` package.
max_iter : int | 'auto'
    Maximum number of iterations during fit. If ``'auto'``, it
    will set maximum iterations to ``1000`` for ``'fastica'``
    and to ``500`` for ``'infomax'``, ``'jamica'``, or ``'picard'``. The
    actual number of iterations it took :meth:`ICA.fit` to complete will be
    stored in the ``n_iter_`` attribute.
allow_ref_meg : bool
    Allow ICA on MEG reference channels. Defaults to False.

    .. versionadded:: 0.18

verbose : bool | str | int | None
    Control verbosity of the logging output. If ``None``, use the default
    verbosity level. See the :ref:`logging documentation <tut-logging>` and
    :func:`mne.verbose` for details. Should only be passed as a keyword
    argument.

## mne.preprocessing.ICA.fit

```python
mne.preprocessing.ICA.fit(self, inst, picks=None, start=None, stop=None, decim=None, reject=None, flat=None, tstep=2.0, reject_by_annotation=True, verbose=None)
```

Run the ICA decomposition on raw data.

Caveat! If supplying a noise covariance keep track of the projections
available in the cov, the raw or the epochs object. For example,
if you are interested in EOG or ECG artifacts, EOG and ECG projections
should be temporally removed before fitting the ICA.

Parameters
----------
inst : instance of Raw or Epochs
    The data to be decomposed.
picks : str | array-like | slice | None
    Channels to include. Slices and lists of integers will be interpreted as 
    channel indices. In lists, channel *type* strings (e.g., ``['meg', 
    'eeg']``) will pick channels of those types, channel *name* strings (e.g., 
    ``['MEG0111', 'MEG2623']`` will pick the given channels. Can also be the 
    string values ``'all'`` to pick all channels, or ``'data'`` to pick 
    :term:`data channels`. None (default) will pick good data channels 
    (excluding reference MEG channels). Note that channels in ``info['bads']`` 
    *will be included* if their names or indices are explicitly provided.
    This selection remains throughout the initialized ICA solution.
start, stop : int | float | None
    First and last sample to include. If float, data will be
    interpreted as time in seconds. If ``None``, data will be used from
    the first sample and to the last sample, respectively.

    .. note:: These parameters only have an effect if ``inst`` is
              `~mne.io.Raw` data.
decim : int | None
    Increment for selecting only each n-th sampling point. If ``None``,
    all samples  between ``start`` and ``stop`` (inclusive) are used.
reject, flat : dict | None
    Rejection parameters based on peak-to-peak amplitude (PTP)
    in the continuous data. Signal periods exceeding the thresholds
    in ``reject`` or less than the thresholds in ``flat`` will be
    removed before fitting the ICA.

    .. note:: These parameters only have an effect if ``inst`` is
              `~mne.io.Raw` data. For `~mne.Epochs`, perform PTP
              rejection via :meth:`~mne.Epochs.drop_bad`.

    Valid keys are all channel types present in the data. Values must
    be integers or floats.

    If ``None``, no PTP-based rejection will be performed. Example::

        reject = dict(
            grad=4000e-13, # T / m (gradiometers)
            mag=4e-12, # T (magnetometers)
            eeg=40e-6, # V (EEG channels)
            eog=250e-6 # V (EOG channels)
        )
        flat = None  # no rejection based on flatness
tstep : float
    Length of data chunks for artifact rejection in seconds.

    .. note:: This parameter only has an effect if ``inst`` is
              `~mne.io.Raw` data.

reject_by_annotation : bool
    Whether to omit bad segments from the data before fitting. If ``True``
    (default), annotated segments whose description begins with ``'bad'`` are
    omitted. If ``False``, no rejection based on annotations is performed.

    Has no effect if ``inst`` is not a :class:`mne.io.Raw` object.

    .. versionadded:: 0.14.0

verbose : bool | str | int | None
    Control verbosity of the logging output. If ``None``, use the default
    verbosity level. See the :ref:`logging documentation <tut-logging>` and
    :func:`mne.verbose` for details. Should only be passed as a keyword
    argument.

Returns
-------
self : instance of ICA
    Returns the modified instance.

## mne.preprocessing.ICA.find_bads_eog

```python
mne.preprocessing.ICA.find_bads_eog(self, inst, ch_name=None, threshold=3.0, start=None, stop=None, l_freq=1, h_freq=10, reject_by_annotation=True, measure='zscore', verbose=None)
```

Detect EOG related components using correlation.

Detection is based on Pearson correlation between the
filtered data and the filtered EOG channel.
Thresholding is based on adaptive z-scoring. The above threshold
components will be masked and the z-score will be recomputed
until no supra-threshold component remains.

Parameters
----------
inst : instance of Raw, Epochs or Evoked
    Object to compute sources from.
ch_name : str
    The name of the channel to use for EOG peak detection.
    The argument is mandatory if the dataset contains no EOG
    channels.
threshold : float | str
    Value above which a feature is classified as outlier.

    - If ``measure`` is ``'zscore'``, defines the threshold on the
      z-score used in the iterative z-scoring method.
    - If ``measure`` is ``'correlation'``, defines the absolute
      threshold on the correlation between 0 and 1.
    - If ``'auto'``, defaults to 3.0 if ``measure`` is ``'zscore'`` and
      0.9 if ``measure`` is ``'correlation'``.
start : int | float | None
    First sample to include. If float, data will be interpreted as
    time in seconds. If None, data will be used from the first sample.
stop : int | float | None
    Last sample to not include. If float, data will be interpreted as
    time in seconds. If None, data will be used to the last sample.
l_freq : float
    Low pass frequency.
h_freq : float
    High pass frequency.

reject_by_annotation : bool
    Whether to omit bad segments from the data before fitting. If ``True``
    (default), annotated segments whose description begins with ``'bad'`` are
    omitted. If ``False``, no rejection based on annotations is performed.

    .. versionadded:: 0.14.0

measure : 'zscore' | 'correlation'
    Which method to use for finding outliers among the components:

    - ``'zscore'`` (default) is the iterative z-scoring method. This method
      computes the z-score of the component's scores and masks the components
      with a z-score above threshold. This process is repeated until no
      supra-threshold component remains.
    - ``'correlation'`` is an absolute raw correlation threshold ranging from 0
      to 1.

    .. versionadded:: 0.21

verbose : bool | str | int | None
    Control verbosity of the logging output. If ``None``, use the default
    verbosity level. See the :ref:`logging documentation <tut-logging>` and
    :func:`mne.verbose` for details. Should only be passed as a keyword
    argument.

Returns
-------
eog_idx : list of int
    The indices of EOG related components, sorted by score.
scores : np.ndarray of float, shape (``n_components_``) | list of array
    The correlation scores.

See Also
--------
find_bads_ecg, find_bads_ref, find_bads_muscle

## mne.preprocessing.ICA.find_bads_ecg

```python
mne.preprocessing.ICA.find_bads_ecg(self, inst, ch_name=None, threshold='auto', start=None, stop=None, l_freq=8, h_freq=16, method='ctps', reject_by_annotation=True, measure='zscore', verbose=None)
```

Detect ECG related components.

Cross-trial phase statistics :footcite:`DammersEtAl2008` or Pearson
correlation can be used for detection.

.. note:: If no ECG channel is available, an artificial ECG channel will be
          created based on cross-channel averaging of ``"mag"`` or ``"grad"``
          channels. If neither of these channel types are available in
          ``inst``, artificial ECG channel creation is impossible.

Parameters
----------
inst : instance of Raw, Epochs or Evoked
    Object to compute sources from.

ch_name : None | str
    The name of the channel to use for ECG peak detection.
    If ``None`` (default), ECG channel is used if present. If ``None`` and
    **no** ECG channel is present, a synthetic ECG channel is created from
    the cross-channel average. This synthetic channel can only be created from
    MEG channels.
threshold : float | 'auto'
    Value above which a feature is classified as outlier. See Notes.

    .. versionchanged:: 0.21
start : int | float | None
    First sample to include. If float, data will be interpreted as
    time in seconds. If None, data will be used from the first sample.
    When working with Epochs or Evoked objects, must be float or None.
stop : int | float | None
    Last sample to not include. If float, data will be interpreted as
    time in seconds. If None, data will be used to the last sample.
    When working with Epochs or Evoked objects, must be float or None.
l_freq : float
    Low pass frequency.
h_freq : float
    High pass frequency.
method : 'ctps' | 'correlation'
    The method used for detection. If ``'ctps'``, cross-trial phase
    statistics :footcite:`DammersEtAl2008` are used to detect
    ECG-related components. See Notes.

reject_by_annotation : bool
    Whether to omit bad segments from the data before fitting. If ``True``
    (default), annotated segments whose description begins with ``'bad'`` are
    omitted. If ``False``, no rejection based on annotations is performed.

    .. versionadded:: 0.14.0

measure : 'zscore' | 'correlation'
    Which method to use for finding outliers among the components:

    - ``'zscore'`` (default) is the iterative z-scoring method. This method
      computes the z-score of the component's scores and masks the components
      with a z-score above threshold. This process is repeated until no
      supra-threshold component remains.
    - ``'correlation'`` is an absolute raw correlation threshold ranging from 0
      to 1.

    .. versionadded:: 0.21

verbose : bool | str | int | None
    Control verbosity of the logging output. If ``None``, use the default
    verbosity level. See the :ref:`logging documentation <tut-logging>` and
    :func:`mne.verbose` for details. Should only be passed as a keyword
    argument.

Returns
-------
ecg_idx : list of int
    The indices of ECG-related components.
scores : np.ndarray of float, shape (``n_components_``)
    If method is 'ctps', the normalized Kuiper index scores. If method
    is 'correlation', the correlation scores.

See Also
--------
find_bads_eog, find_bads_ref, find_bads_muscle

Notes
-----
The ``threshold``, ``method``, and ``measure`` parameters interact in
the following ways:

- If ``method='ctps'``, ``threshold`` refers to the maximum normalized
  Kuiper index across time, and ``threshold='auto'`` sets the threshold
  to 0.3, independent of the sampling frequency and number of trials.
- If ``method='correlation'`` and ``measure='correlation'``,
  ``threshold`` refers to the Pearson correlation value, and
  ``threshold='auto'`` sets the threshold to 0.9.
- If ``method='correlation'`` and ``measure='zscore'``, ``threshold``
  refers to the z-score value (i.e., standard deviations) used in the
  iterative z-scoring method, and ``threshold='auto'`` sets the
  threshold to 3.0.

## mne.preprocessing.find_eog_events

```python
mne.preprocessing.find_eog_events(raw, event_id=998, l_freq=1, h_freq=10, filter_length='10s', ch_name=None, tstart=0, reject_by_annotation=False, thresh=None, verbose=None)
```

Locate EOG artifacts.

.. note:: To control true-positive and true-negative detection rates, you
          may adjust the ``thresh`` parameter.

Parameters
----------
raw : instance of Raw
    The raw data.
event_id : int
    The index to assign to found events.
l_freq : float
    Low cut-off frequency to apply to the EOG channel in Hz.
h_freq : float
    High cut-off frequency to apply to the EOG channel in Hz.
filter_length : str | int | None
    Number of taps to use for filtering.

ch_name : str | list of str | None
    The name of the channel(s) to use for EOG peak detection. If a string,
    can be an arbitrary channel. This doesn't have to be a channel of
    ``eog`` type; it could, for example, also be an ordinary EEG channel
    that was placed close to the eyes, like ``Fp1`` or ``Fp2``.

    Multiple channel names can be passed as a list of strings.

    If ``None`` (default), use the channel(s) in ``raw`` with type ``eog``.
tstart : float
    Start detection after tstart seconds.
reject_by_annotation : bool
    Whether to omit data that is annotated as bad.
thresh : float | None
    Threshold to trigger the detection of an EOG event. This controls the
    thresholding of the underlying peak-finding algorithm. Larger values
    mean that fewer peaks (i.e., fewer EOG events) will be detected.
    If ``None``, use the default of ``(max(eog) - min(eog)) / 4``,
    with ``eog`` being the filtered EOG signal.

verbose : bool | str | int | None
    Control verbosity of the logging output. If ``None``, use the default
    verbosity level. See the :ref:`logging documentation <tut-logging>` and
    :func:`mne.verbose` for details. Should only be passed as a keyword
    argument.

Returns
-------
eog_events : array
    Events.

See Also
--------
create_eog_epochs
compute_proj_eog

## mne.preprocessing.find_ecg_events

```python
mne.preprocessing.find_ecg_events(raw, event_id=999, ch_name=None, tstart=0.0, l_freq=5, h_freq=35, qrs_threshold='auto', filter_length='10s', return_ecg=False, reject_by_annotation=True, verbose=None)
```

Find ECG events by localizing the R wave peaks.

Parameters
----------
raw : instance of Raw
    The raw data.

event_id : int
    The index to assign to found ECG events.

ch_name : None | str
    The name of the channel to use for ECG peak detection.
    If ``None`` (default), ECG channel is used if present. If ``None`` and
    **no** ECG channel is present, a synthetic ECG channel is created from
    the cross-channel average. This synthetic channel can only be created from
    MEG channels.

tstart : float
    Start ECG detection after ``tstart`` seconds. Useful when the beginning
    of the run is noisy.

l_freq : float
    Low pass frequency to apply to the ECG channel while finding events.
h_freq : float
    High pass frequency to apply to the ECG channel while finding events.
qrs_threshold : float | str
    Between 0 and 1. qrs detection threshold. Can also be "auto" to
    automatically choose the threshold that generates a reasonable
    number of heartbeats (40-160 beats / min).

filter_length : str | int | None
    Number of taps to use for filtering.
return_ecg : bool
    Return the ECG data. This is especially useful if no ECG channel
    is present in the input data, so one will be synthesized (only works if MEG
    channels are present in the data). Defaults to ``False``.

reject_by_annotation : bool
    Whether to omit bad segments from the data before fitting. If ``True``
    (default), annotated segments whose description begins with ``'bad'`` are
    omitted. If ``False``, no rejection based on annotations is performed.

    .. versionadded:: 0.18

verbose : bool | str | int | None
    Control verbosity of the logging output. If ``None``, use the default
    verbosity level. See the :ref:`logging documentation <tut-logging>` and
    :func:`mne.verbose` for details. Should only be passed as a keyword
    argument.

Returns
-------
ecg_events : array
    The events corresponding to the peaks of the R waves.
ch_ecg : int | None
    Index of channel used.
average_pulse : float
    The estimated average pulse. If no ECG events could be found, this will
    be zero.
ecg : array | None
    The ECG data of the synthesized ECG channel, if any. This will only
    be returned if ``return_ecg=True`` was passed.

See Also
--------
create_ecg_epochs
compute_proj_ecg

## mne.preprocessing.create_eog_epochs

```python
mne.preprocessing.create_eog_epochs(raw, ch_name=None, event_id=998, picks=None, tmin=-0.5, tmax=0.5, l_freq=1, h_freq=10, reject=None, flat=None, baseline=None, preload=True, reject_by_annotation=True, thresh=None, decim=1, verbose=None)
```

Conveniently generate epochs around EOG artifact events.

This function will:

#. Filter the EOG data channel.

#. Find the peaks of eyeblinks in the EOG data using
   :func:`mne.preprocessing.find_eog_events`.

#. Create `~mne.Epochs` around the eyeblinks.

Parameters
----------
raw : instance of Raw
    The raw data.

ch_name : str | list of str | None
    The name of the channel(s) to use for EOG peak detection. If a string,
    can be an arbitrary channel. This doesn't have to be a channel of
    ``eog`` type; it could, for example, also be an ordinary EEG channel
    that was placed close to the eyes, like ``Fp1`` or ``Fp2``.

    Multiple channel names can be passed as a list of strings.

    If ``None`` (default), use the channel(s) in ``raw`` with type ``eog``.
event_id : int
    The index to assign to found events.
picks : str | array-like | slice | None
    Channels to include. Slices and lists of integers will be interpreted as 
    channel indices. In lists, channel *type* strings (e.g., ``['meg', 
    'eeg']``) will pick channels of those types, channel *name* strings (e.g., 
    ``['MEG0111', 'MEG2623']`` will pick the given channels. Can also be the 
    string values ``'all'`` to pick all channels, or ``'data'`` to pick 
    :term:`data channels`. None (default) will pick all channels. Bad channels 
    are included by default. Note that channels in ``info['bads']`` *will be 
    included* if their names or indices are explicitly provided.
tmin : float
    Start time before event.
tmax : float
    End time after event.
l_freq : float
    Low pass frequency to apply to the EOG channel while finding events.
h_freq : float
    High pass frequency to apply to the EOG channel while finding events.
reject : dict | None
    Rejection parameters based on peak-to-peak amplitude.
    Valid keys are 'grad' | 'mag' | 'eeg' | 'eog' | 'ecg'.
    If reject is None then no rejection is done. Example::

        reject = dict(grad=4000e-13, # T / m (gradiometers)
                      mag=4e-12, # T (magnetometers)
                      eeg=40e-6, # V (EEG channels)
                      eog=250e-6 # V (EOG channels)
                      )

flat : dict | None
    Rejection parameters based on flatness of signal.
    Valid keys are 'grad' | 'mag' | 'eeg' | 'eog' | 'ecg', and values
    are floats that set the minimum acceptable peak-to-peak amplitude.
    If flat is None then no rejection is done.
baseline : tuple or list of length 2, or None
    The time interval to apply rescaling / baseline correction.
    If None do not apply it. If baseline is (a, b)
    the interval is between "a (s)" and "b (s)".
    If a is None the beginning of the data is used
    and if b is None then b is set to the end of the interval.
    If baseline is equal to (None, None) all the time
    interval is used. If None, no correction is applied.
preload : bool
    Preload epochs or not.

reject_by_annotation : bool
    Whether to reject based on annotations. If ``True`` (default), epochs
    overlapping with segments whose description begins with ``'bad'`` are
    rejected. If ``False``, no rejection based on annotations is performed.

    .. versionadded:: 0.14.0
thresh : float
    Threshold to trigger EOG event.

decim : int
    Factor by which to subsample the data.

    .. warning:: Low-pass filtering is not performed, this simply selects
                 every Nth sample (where N is the value passed to
                 ``decim``), i.e., it compresses the signal (see Notes).
                 If the data are not properly filtered, aliasing artifacts
                 may occur.
                 See :ref:`resampling-and-decimating` for more information.

    .. versionadded:: 0.21.0

verbose : bool | str | int | None
    Control verbosity of the logging output. If ``None``, use the default
    verbosity level. See the :ref:`logging documentation <tut-logging>` and
