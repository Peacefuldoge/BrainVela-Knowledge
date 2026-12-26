# MNE-Python 1.13.2 Spectral Analysis & Epochs API Reference

Source: Installed `mne` package v1.13.2 docstrings.

## mne.io.BaseRaw.compute_psd

```python
mne.io.BaseRaw.compute_psd(self, method: Literal['welch', 'multitaper'] = 'welch', fmin: float = 0, fmax: float = inf, tmin: float | None = None, tmax: float | None = None, picks: str | numpy.ndarray | slice | None = None, exclude: Union[list[str], tuple[str, ...], Literal['bads']] = (), proj: bool = False, remove_dc: bool = True, reject_by_annotation: bool = True, *, n_jobs: int | None = 1, verbose: bool | str | int | None = None, **method_kw) -> mne.time_frequency.spectrum.Spectrum
```

Perform spectral analysis on sensor data.

Parameters
----------

method : ``'welch'`` | ``'multitaper'``
    Spectral estimation method. ``'welch'`` uses Welch's
    method :footcite:p:`Welch1967`, ``'multitaper'`` uses DPSS
    tapers :footcite:p:`Slepian1978`.
    Note that ``"multitaper"`` cannot be used if ``reject_by_annotation=True``
    and there are ``"bad_*"`` annotations in the :class:`~mne.io.Raw` data;
    in such cases use ``"welch"``. Default is ``'welch'``.
fmin, fmax : float
    The lower- and upper-bound on frequencies of interest. Default is
    ``fmin=0, fmax=np.inf`` (spans all frequencies present in the data).
tmin, tmax : float | None
    First and last times to include, in seconds. ``None`` uses the first or
    last time present in the data. Default is ``tmin=None, tmax=None`` (all
    times).
picks : str | array-like | slice | None
    Channels to include. Slices and lists of integers will be interpreted as 
    channel indices. In lists, channel *type* strings (e.g., ``['meg', 
    'eeg']``) will pick channels of those types, channel *name* strings (e.g., 
    ``['MEG0111', 'MEG2623']`` will pick the given channels. Can also be the 
    string values ``'all'`` to pick all channels, or ``'data'`` to pick 
    :term:`data channels`. None (default) will pick good data channels 
    (excluding reference MEG channels). Note that channels in ``info['bads']`` 
    *will be included* if their names or indices are explicitly provided.
exclude : list of str | 'bads'
    Channel names to exclude. If ``'bads'``, channels
    in ``info['bads']`` are excluded; pass an empty list to
    include all channels (including "bad" channels, if any).
proj : bool
    Whether to apply SSP projection vectors before spectral estimation.
    Default is ``False``.

remove_dc : bool
    If ``True``, the mean is subtracted from each segment before computing
    its spectrum.
reject_by_annotation : bool
    Whether to omit bad spans of data before spectral estimation. If
    ``True``, spans with annotations whose description begins with
    ``bad`` will be omitted.
n_jobs : int | None
    The number of jobs to run in parallel. If ``-1``, it is set
    to the number of CPU cores. Requires the :mod:`joblib` package.
    ``None`` (default) is a marker for 'unset' that will be interpreted
    as ``n_jobs=1`` (sequential execution) unless the call is performed under
    a :class:`joblib:joblib.parallel_config` context manager that sets another
    value for ``n_jobs``.

verbose : bool | str | int | None
    Control verbosity of the logging output. If ``None``, use the default
    verbosity level. See the :ref:`logging documentation <tut-logging>` and
    :func:`mne.verbose` for details. Should only be passed as a keyword
    argument.
**method_kw
    Additional keyword arguments passed to the spectral estimation
    function (e.g., ``n_fft, n_overlap, n_per_seg, average, window``
    for Welch method, or ``bandwidth, adaptive, low_bias, normalization``
    for multitaper method). See :func:`~mne.time_frequency.psd_array_welch`
    and :func:`~mne.time_frequency.psd_array_multitaper` for details. Note
    that for Welch method if ``n_fft`` is unspecified its default will be
    the smaller of ``2048`` or the number of available time samples (taking into
    account ``tmin`` and ``tmax``), not ``256`` as in
    :func:`~mne.time_frequency.psd_array_welch`.

Returns
-------
spectrum : instance of Spectrum
    The spectral representation of the data.

Notes
-----
.. versionadded:: 1.2

References
----------
.. footbibliography::

## mne.time_frequency.psd_array_welch

```python
mne.time_frequency.psd_array_welch(x, sfreq, fmin=0, fmax=inf, n_fft=256, n_overlap=0, n_per_seg=None, n_jobs=None, average='mean', window='hamming', remove_dc=True, *, output='power', verbose=None)
```

Compute power spectral density (PSD) using Welch's method.

Welch's method is described in :footcite:t:`Welch1967`.

Parameters
----------
x : array, shape=(..., n_times)
    The data to compute PSD from.
sfreq : float
    The sampling frequency.
fmin : float
    The lower frequency of interest.
fmax : float
    The upper frequency of interest.
n_fft : int
    The length of FFT used, must be ``>= n_per_seg`` (default: 256).
    The segments will be zero-padded if ``n_fft > n_per_seg``.
n_overlap : int
    The number of points of overlap between segments. Will be adjusted
    to be <= n_per_seg. The default value is 0.
n_per_seg : int | None
    Length of each Welch segment (windowed with a Hamming window). Defaults
    to None, which sets n_per_seg equal to n_fft.
n_jobs : int | None
    The number of jobs to run in parallel. If ``-1``, it is set
    to the number of CPU cores. Requires the :mod:`joblib` package.
    ``None`` (default) is a marker for 'unset' that will be interpreted
    as ``n_jobs=1`` (sequential execution) unless the call is performed under
    a :class:`joblib:joblib.parallel_config` context manager that sets another
    value for ``n_jobs``.
average : str | None
    How to average the segments. If ``mean`` (default), calculate the
    arithmetic mean. If ``median``, calculate the median, corrected for
    its bias relative to the mean. If ``None``, returns the unaggregated
    segments.

    .. versionadded:: 0.19.0
window : str | float | tuple
    Windowing function to use. See :func:`scipy.signal.get_window`.

    .. versionadded:: 0.22.0

remove_dc : bool
    If ``True``, the mean is subtracted from each segment before computing
    its spectrum.

output : str
    The format of the returned ``psds`` array, ``'complex'`` or
    ``'power'``:

    * ``'power'`` : the power spectral density is returned.
    * ``'complex'`` : the complex fourier coefficients are returned per
      window.

    .. versionadded:: 1.4.0

verbose : bool | str | int | None
    Control verbosity of the logging output. If ``None``, use the default
    verbosity level. See the :ref:`logging documentation <tut-logging>` and
    :func:`mne.verbose` for details. Should only be passed as a keyword
    argument.

Returns
-------
psds : ndarray, shape (..., n_freqs) or (..., n_freqs, n_segments)
    The power spectral densities. If ``average='mean`` or
    ``average='median'``, the returned array will have the same shape
    as the input data plus an additional frequency dimension.
    If ``average=None``, the returned array will have the same shape as
    the input data plus two additional dimensions corresponding to
    frequencies and the unaggregated segments, respectively.
freqs : ndarray, shape (n_freqs,)
    The frequencies.

Notes
-----
.. versionadded:: 0.14.0

References
----------
.. footbibliography::

## mne.Epochs

```python
mne.Epochs(raw: 'BaseRaw', events: numpy.ndarray | None = None, event_id: int | list[int] | dict | str | list[str] | None = None, tmin: float = -0.2, tmax: float = 0.5, baseline: tuple[float | None, float | None] | None = (None, 0), picks: str | numpy.ndarray | slice | None = None, preload: bool = False, reject: dict | None = None, flat: dict | None = None, proj: Union[bool, Literal['delayed']] = True, decim: int = 1, reject_tmin: float | None = None, reject_tmax: float | None = None, detrend: int | None = None, on_missing: Literal['raise', 'warn', 'ignore'] = 'raise', reject_by_annotation: bool = True, metadata: 'DataFrame | None' = None, event_repeated: str = 'error', *, on_outside: Literal['warn', 'raise', 'ignore'] = 'warn', verbose: bool | str | int | None = None)
```

Epochs extracted from a Raw instance.

Parameters
----------

raw : Raw object
    An instance of `~mne.io.Raw`.

    .. note::
        If ``raw`` contains annotations, ``Epochs`` can be constructed around
        ``raw.annotations.onset``, but note that the durations of the annotations
        are ignored in this case.

events : ndarray of int, shape (n_events, 3)
    The identity and timing of experimental events, around which the epochs were
    created. See :term:`events` for more information.Events that don't match
    the events of interest as specified by ``event_id`` will be marked as
    ``IGNORED`` in the drop log.

    .. versionchanged:: 1.7
        Allow ``events=None`` to use ``raw.annotations.onset`` as the source of
        epoch times.

event_id : int | list of int | dict | str | list of str | None
    The id of the :term:`events` to consider. If dict, the keys can later be
    used to access associated :term:`events`. Example:
    dict(auditory=1, visual=3). If int, a dict will be created with the id as
    string. If a list of int, all :term:`events` with the IDs specified in the list
    are used. If a str or list of str, ``events`` must be ``None`` to use annotations
    and then the IDs must be the name(s) of the annotations to use.
    If None, all :term:`events` will be used and a dict is created
    with string integer names corresponding to the event id integers.

tmin, tmax : float
    Start and end time of the epochs in seconds, relative to the time-locked
    event. The closest or matching samples corresponding to the start and end
    time are included. Defaults to ``-0.2`` and ``0.5``, respectively.

baseline : None | tuple of length 2
    The time interval to consider as "baseline" when applying baseline
    correction. If ``None``, do not apply baseline correction.
    If a tuple ``(a, b)``, the interval is between ``a`` and ``b``
    (in seconds), including the endpoints.
    If ``a`` is ``None``, the **beginning** of the data is used; and if ``b``
    is ``None``, it is set to the **end** of the data.
    If ``(None, None)``, the entire time interval is used.

    .. note::
        The baseline ``(a, b)`` includes both endpoints, i.e. all timepoints ``t``
        such that ``a <= t <= b``.

    Correction is applied **to each epoch and channel individually** in the
    following way:

    1. Calculate the mean signal of the baseline period.
    2. Subtract this mean from the **entire** epoch.

    Defaults to ``(None, 0)``, i.e. beginning of the data until
    time point zero.
picks : str | array-like | slice | None
    Channels to include. Slices and lists of integers will be interpreted as 
    channel indices. In lists, channel *type* strings (e.g., ``['meg', 
    'eeg']``) will pick channels of those types, channel *name* strings (e.g., 
    ``['MEG0111', 'MEG2623']`` will pick the given channels. Can also be the 
    string values ``'all'`` to pick all channels, or ``'data'`` to pick 
    :term:`data channels`. None (default) will pick all channels. Bad channels 
    are included by default. Note that channels in ``info['bads']`` *will be 
    included* if their names or indices are explicitly provided.
preload : bool
    
    Load all epochs from disk when creating the object
    or wait before accessing each epoch (more memory
    efficient but can be slower).

reject : dict | None
    Reject epochs based on **maximum** peak-to-peak signal amplitude (PTP),
    i.e. the absolute difference between the lowest and the highest signal
    value. In each individual epoch, the PTP is calculated for every channel.
    If the PTP of any one channel exceeds the rejection threshold, the
    respective epoch will be dropped.

    The dictionary keys correspond to the different channel types; valid
    **keys** can be any channel type present in the object.

    Example::

        reject = dict(grad=4000e-13,  # unit: T / m (gradiometers)
                      mag=4e-12,      # unit: T (magnetometers)
                      eeg=40e-6,      # unit: V (EEG channels)
                      eog=250e-6      # unit: V (EOG channels)
                      )

    .. note:: Since rejection is based on a signal **difference**
              calculated for each channel separately, applying baseline
              correction does not affect the rejection procedure, as the
