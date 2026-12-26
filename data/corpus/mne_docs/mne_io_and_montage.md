# MNE-Python 1.13.2 Data I/O & Montage API Reference

Source: Installed `mne` package v1.13.2 docstrings.

## mne.io.read_raw_edf

```python
mne.io.read_raw_edf(input_fname: pathlib.Path | str | typing.IO, eog: list | tuple | None = None, misc: list | tuple | None = None, stim_channel: Union[Literal['auto'], str, list, int] = 'auto', exclude: list[str] | str | tuple[str, ...] = (), infer_types: bool = False, include: list[str] | str | None = None, preload: bool | str = False, units: dict | str | None = None, encoding: str = 'utf8', exclude_after_unique: bool = False, *, verbose: bool | str | int | None = None) -> mne.io.edf.edf.RawEDF
```

Reader function for EDF and EDF+ files.

Parameters
----------
input_fname : path-like
    Path to the EDF or EDF+ file or EDF/EDF+ file itself. If a file-like
    object is provided, preload must be used.

    .. versionchanged:: 1.10
        Added support for file-like objects
eog : list or tuple
    Names of channels or list of indices that should be designated EOG
    channels. Values should correspond to the electrodes in the file.
    Default is None.
misc : list or tuple
    Names of channels or list of indices that should be designated MISC
    channels. Values should correspond to the electrodes in the file.
    Default is None.
stim_channel : ``'auto'`` | str | list of str | int | list of int
    Defaults to ``'auto'``, which means that channels named ``'status'`` or
    ``'trigger'`` (case insensitive) are set to STIM. If str (or list of
    str), all channels matching the name(s) are set to STIM. If int (or
    list of ints), channels corresponding to the indices are set to STIM.
exclude : list of str | str
    Channel names to exclude. This can help when reading data with
    different sampling rates to avoid unnecessary resampling. A str is
    interpreted as a regular expression.
infer_types : bool
    If True, try to infer channel types from channel labels. If a channel
    label starts with a known type (such as 'EEG') followed by a space and
    a name (such as 'Fp1'), the channel type will be set accordingly, and
    the channel will be renamed to the original label without the prefix.
    For unknown prefixes, the type will be 'EEG' and the name will not be
    modified. If False, do not infer types and assume all channels are of
    type 'EEG'.

    .. versionadded:: 0.24.1
include : list of str | str
    Channel names to be included. A str is interpreted as a regular
    expression. 'exclude' must be empty if include is assigned.

    .. versionadded:: 1.1

preload : bool | str
    Preload data into memory for data manipulation and faster indexing.
    If True, the data will be preloaded into memory (fast, requires
    large amount of memory). If preload is a string, it is the name of a
    freshly created memory-mapped file used to store the data on the hard
    drive (slower, requires less memory). An existing file is overwritten.
    The caller owns the file and is responsible for removing it after the
    Raw object is no longer in use. For supported Raw readers, the exact string
    ``"auto"`` instead reuses decoded data below the directory configured by
    :func:`mne.set_cache_dir`. Entries persist without a size limit and are mapped
    copy-on-write. Use ``Path("auto")`` for a literal filename.

    .. versionchanged:: 1.13
       Support for the ``"auto"`` decoded-data cache was added.

units : dict | str
    The units of the channels as stored in the file. This argument
    is useful only if the units are missing from the original file.
    If a dict, it must map a channel name to its unit, and if str
    it is assumed that all channels have the same units.

encoding : str
    Encoding of annotations channel(s). Default is "utf8" (the only correct
    encoding according to the EDF+ standard).

exclude_after_unique : bool
    If True, exclude channels are searched for after they have been made
    unique. This is useful to choose channels that have been made unique
    by adding a suffix.  If False, the original names are checked.

    .. versionchanged:: 1.7

verbose : bool | str | int | None
    Control verbosity of the logging output. If ``None``, use the default
    verbosity level. See the :ref:`logging documentation <tut-logging>` and
    :func:`mne.verbose` for details. Should only be passed as a keyword
    argument.

Returns
-------
raw : instance of RawEDF
    The raw instance.
    See :class:`mne.io.Raw` for documentation of attributes and methods.

See Also
--------
mne.io.read_raw_bdf : Reader function for BDF files.
mne.io.read_raw_gdf : Reader function for GDF files.
mne.export.export_raw : Export function for EDF files.
mne.io.Raw : Documentation of attributes and methods of RawEDF.

Notes

## mne.io.read_raw_bdf

```python
mne.io.read_raw_bdf(input_fname: pathlib.Path | str | typing.IO, eog: list | tuple | None = None, misc: list | tuple | None = None, stim_channel: Union[Literal['auto'], str, list, int] = 'auto', exclude: list[str] | str | tuple[str, ...] = (), infer_types: bool = False, include: list[str] | str | None = None, preload: bool | str = False, units: dict | str | None = None, encoding: str = 'utf8', exclude_after_unique: bool = False, *, verbose: bool | str | int | None = None) -> mne.io.edf.edf.RawBDF
```

Reader function for BDF files.

Parameters
----------
input_fname : path-like | file-like
    Path to the BDF file of BDF file itself. If a file-like object is
    provided, preload must be used.

    .. versionchanged:: 1.10
        Added support for file-like objects
eog : list or tuple
    Names of channels or list of indices that should be designated EOG
    channels. Values should correspond to the electrodes in the file.
    Default is None.
misc : list or tuple
    Names of channels or list of indices that should be designated MISC
    channels. Values should correspond to the electrodes in the file.
    Default is None.
stim_channel : ``'auto'`` | str | list of str | int | list of int
    Defaults to ``'auto'``, which means that channels named ``'status'`` or
    ``'trigger'`` (case insensitive) are set to STIM. If str (or list of
    str), all channels matching the name(s) are set to STIM. If int (or
    list of ints), channels corresponding to the indices are set to STIM.
exclude : list of str | str
    Channel names to exclude. This can help when reading data with
    different sampling rates to avoid unnecessary resampling. A str is
    interpreted as a regular expression.
infer_types : bool
    If True, try to infer channel types from channel labels. If a channel
    label starts with a known type (such as 'EEG') followed by a space and
    a name (such as 'Fp1'), the channel type will be set accordingly, and
    the channel will be renamed to the original label without the prefix.
    For unknown prefixes, the type will be 'EEG' and the name will not be
    modified. If False, do not infer types and assume all channels are of
    type 'EEG'.

    .. versionadded:: 0.24.1
include : list of str | str
    Channel names to be included. A str is interpreted as a regular
    expression. 'exclude' must be empty if include is assigned.

    .. versionadded:: 1.1

preload : bool | str
    Preload data into memory for data manipulation and faster indexing.
    If True, the data will be preloaded into memory (fast, requires
    large amount of memory). If preload is a string, it is the name of a
    freshly created memory-mapped file used to store the data on the hard
    drive (slower, requires less memory). An existing file is overwritten.
    The caller owns the file and is responsible for removing it after the
    Raw object is no longer in use. For supported Raw readers, the exact string
    ``"auto"`` instead reuses decoded data below the directory configured by
    :func:`mne.set_cache_dir`. Entries persist without a size limit and are mapped
    copy-on-write. Use ``Path("auto")`` for a literal filename.

    .. versionchanged:: 1.13
       Support for the ``"auto"`` decoded-data cache was added.

units : dict | str
    The units of the channels as stored in the file. This argument
    is useful only if the units are missing from the original file.
    If a dict, it must map a channel name to its unit, and if str
    it is assumed that all channels have the same units.

encoding : str
    Encoding of annotations channel(s). Default is "utf8" (the only correct
    encoding according to the EDF+ standard).

exclude_after_unique : bool
    If True, exclude channels are searched for after they have been made
    unique. This is useful to choose channels that have been made unique
    by adding a suffix.  If False, the original names are checked.

    .. versionchanged:: 1.7

verbose : bool | str | int | None
    Control verbosity of the logging output. If ``None``, use the default
    verbosity level. See the :ref:`logging documentation <tut-logging>` and
    :func:`mne.verbose` for details. Should only be passed as a keyword
    argument.

Returns
-------
raw : instance of RawBDF
    The raw instance.
    See :class:`mne.io.Raw` for documentation of attributes and methods.

See Also
--------
mne.io.read_raw_edf : Reader function for EDF and EDF+ files.
mne.io.read_raw_gdf : Reader function for GDF files.
mne.io.Raw : Documentation of attributes and methods of RawEDF.

Notes
-----

## mne.io.read_raw_eeglab

```python
mne.io.read_raw_eeglab(input_fname: pathlib.Path | str, eog: Union[list, tuple, Literal['auto']] = (), preload: bool | str = False, uint16_codec: str | None = None, montage_units: str = 'auto', verbose: bool | str | int | None = None) -> 'RawEEGLAB'
```

Read an EEGLAB .set file.

Parameters
----------
input_fname : path-like
    Path to the ``.set`` file. If the data is stored in a separate ``.fdt``
    file, it is expected to be in the same folder as the ``.set`` file.
eog : list | tuple | ``'auto'``
    Names or indices of channels that should be designated EOG channels.
    If 'auto', the channel names containing ``EOG`` or ``EYE`` are used.
    Defaults to empty tuple.

preload : bool | str
    Preload data into memory for data manipulation and faster indexing.
    If True, the data will be preloaded into memory (fast, requires
    large amount of memory). If preload is a string, it is the name of a
    freshly created memory-mapped file used to store the data on the hard
    drive (slower, requires less memory). An existing file is overwritten.
    The caller owns the file and is responsible for removing it after the
    Raw object is no longer in use. For supported Raw readers, the exact string
    ``"auto"`` instead reuses decoded data below the directory configured by
    :func:`mne.set_cache_dir`. Entries persist without a size limit and are mapped
    copy-on-write. Use ``Path("auto")`` for a literal filename.

    .. versionchanged:: 1.13
       Support for the ``"auto"`` decoded-data cache was added.

uint16_codec : str | None
    If your set file contains non-ascii characters, sometimes reading
    it may fail and give rise to error message stating that "buffer is
    too small". ``uint16_codec`` allows to specify what codec (for example:
    'latin1' or 'utf-8') should be used when reading character arrays and
    can therefore help you solve this problem.

montage_units : str
    Units that channel positions are represented in. Defaults to "mm"
    (millimeters), but can be any prefix + "m" combination (including just
    "m" for meters).

    .. versionadded:: 1.3

    .. versionchanged:: 1.6
       Support for ``'auto'`` was added and is the new default.

verbose : bool | str | int | None
    Control verbosity of the logging output. If ``None``, use the default
    verbosity level. See the :ref:`logging documentation <tut-logging>` and
    :func:`mne.verbose` for details. Should only be passed as a keyword
    argument.

Returns
-------
raw : instance of RawEEGLAB
    A Raw object containing EEGLAB .set data.
    See :class:`mne.io.Raw` for documentation of attributes and methods.

See Also
--------
mne.io.Raw : Documentation of attributes and methods of RawEEGLAB.

Notes
-----
.. versionadded:: 0.11.0

## mne.io.read_raw_brainvision

```python
mne.io.read_raw_brainvision(vhdr_fname: pathlib.Path | str, eog: list | tuple = ('HEOGL', 'HEOGR', 'VEOGb'), misc: Union[list, tuple, Literal['auto']] = 'auto', scale: float = 1.0, ignore_marker_types: bool = False, overrides: dict | None = None, preload: bool | str = False, verbose: bool | str | int | None = None) -> mne.io.brainvision.brainvision.RawBrainVision
```

Reader for Brain Vision EEG file.

Parameters
----------
vhdr_fname : path-like
    Path to the EEG header file.
eog : list of (int | str) | tuple of (int | str)
    Names of channels or list of indices that should be designated EOG channels.
    Values should correspond to the header file Default is ``('HEOGL', 'HEOGR',
    'VEOGb')``.
misc : list of (int | str) | tuple of (int | str) | ``'auto'``
    Names of channels or list of indices that should be designated MISC channels.
    Values should correspond to the electrodes in the header file. If ``'auto'``,
    units in header file are used for inferring misc channels. Default is
    ``'auto'``.
scale : float
    The scaling factor for EEG data. Unless specified otherwise by header file,
    units are in microvolts. Default scale factor is 1.
ignore_marker_types : bool
    If ``True``, ignore marker types and only use marker descriptions. Default is
    ``False``.

    .. versionadded:: 1.8

overrides : dict | None
    Optional overrides for values parsed from the ``.vhdr`` header. Used to
    read non-spec-compliant files where the header contradicts the actual
    layout. ``None`` (default) keeps stock behavior. Recognized keys:

    ``"data_fname"`` (path-like)
        Replaces ``[Common Infos] DataFile=``. Relative paths resolve against
        the directory of ``vhdr_fname``.
    ``"marker_fname"`` (path-like or ``False``)
        Replaces ``[Common Infos] MarkerFile=``. ``False`` skips annotation
        reading.
    ``"n_channels"`` (int)
        Replaces ``[Common Infos] NumberOfChannels``. For ``.ahdr`` files,
        this is the user-facing count.
    ``"sfreq"`` (float)
        Overrides the sampling frequency.
    ``"ch_names"`` (list[str])
        Replaces names from ``[Channel Infos]``. Length must equal
        ``n_channels`` (for ``.ahdr`` files, ``n_channels - 1`` is also
        accepted; the synthetic AHDR name is appended automatically).
    ``"units_fallback"`` (str, e.g. ``"µV"``)
        Recovers an incomplete ``[Channel Infos]`` section by filling missing
        entries with ``resolution=1.0`` and this unit; missing names become
        ``"Ch<N>"``.
    ``"data_orientation"`` (``"MULTIPLEXED"`` | ``"VECTORIZED"``)
        Replaces ``[Common Infos] DataOrientation=``.
    ``"data_format"`` (``"BINARY"`` | ``"ASCII"``)
        Replaces ``[Common Infos] DataFormat=``.
    ``"binary_format"`` (``"INT_16"`` | ``"INT_32"`` | ``"IEEE_FLOAT_32"``)
        Replaces ``[Binary Infos] BinaryFormat=``. Only consulted when the
        effective ``DataFormat`` is ``"BINARY"``.

    Each applied override is logged at INFO level. Unknown keys raise
    ``ValueError``.

    .. versionadded:: 1.13

preload : bool | str
    Preload data into memory for data manipulation and faster indexing.
    If True, the data will be preloaded into memory (fast, requires
    large amount of memory). If preload is a string, it is the name of a
    freshly created memory-mapped file used to store the data on the hard
    drive (slower, requires less memory). An existing file is overwritten.
    The caller owns the file and is responsible for removing it after the
    Raw object is no longer in use. For supported Raw readers, the exact string
    ``"auto"`` instead reuses decoded data below the directory configured by
    :func:`mne.set_cache_dir`. Entries persist without a size limit and are mapped
    copy-on-write. Use ``Path("auto")`` for a literal filename.

    .. versionchanged:: 1.13
       Support for the ``"auto"`` decoded-data cache was added.

verbose : bool | str | int | None
    Control verbosity of the logging output. If ``None``, use the default
    verbosity level. See the :ref:`logging documentation <tut-logging>` and
    :func:`mne.verbose` for details. Should only be passed as a keyword
    argument.

Returns
-------
raw : instance of RawBrainVision
    A Raw object containing BrainVision data. See :class:`mne.io.Raw` for
    documentation of attributes and methods.

See Also
--------
mne.io.Raw : Documentation of attributes and methods of RawBrainVision.

Notes
-----
If the BrainVision header file contains impedance measurements, these may be

## mne.io.read_raw_fif

```python
mne.io.read_raw_fif(fname: pathlib.Path | str | typing.IO, allow_maxshield: bool | str = False, preload: bool | str = False, on_split_missing: str = 'raise', verbose: bool | str | int | None = None) -> mne.io.fiff.raw.Raw
```

Reader function for Raw FIF data.

Parameters
----------
fname : path-like | file-like
    The raw filename to load. For files that have automatically been split,
    the split part will be automatically loaded. Filenames should end
    with raw.fif, raw.fif.gz, raw_sss.fif, raw_sss.fif.gz, raw_tsss.fif,
    raw_tsss.fif.gz, or _meg.fif. If a file-like object is provided,
    preloading must be used.

    .. versionchanged:: 0.18
       Support for file-like objects.
allow_maxshield : bool | str
    If True, allow loading of data that has been recorded with internal
    active compensation (MaxShield). Data recorded with MaxShield should
    generally not be loaded directly, but should first be processed using
    SSS/tSSS to remove the compensation signals that may also affect brain
    activity. Can also be "yes" to load without eliciting a warning.

preload : bool | str
    Preload data into memory for data manipulation and faster indexing.
    If True, the data will be preloaded into memory (fast, requires
    large amount of memory). If preload is a string, it is the name of a
    freshly created memory-mapped file used to store the data on the hard
    drive (slower, requires less memory). An existing file is overwritten.
    The caller owns the file and is responsible for removing it after the
    Raw object is no longer in use. For supported Raw readers, the exact string
    ``"auto"`` instead reuses decoded data below the directory configured by
    :func:`mne.set_cache_dir`. Entries persist without a size limit and are mapped
    copy-on-write. Use ``Path("auto")`` for a literal filename.

    .. versionchanged:: 1.13
       Support for the ``"auto"`` decoded-data cache was added.

on_split_missing : str
    Can be ``'raise'`` (default) to raise an error, ``'warn'`` to emit a
    warning, or ``'ignore'`` to ignore when split file is missing.

    .. versionadded:: 0.22

verbose : bool | str | int | None
    Control verbosity of the logging output. If ``None``, use the default
    verbosity level. See the :ref:`logging documentation <tut-logging>` and
    :func:`mne.verbose` for details. Should only be passed as a keyword
    argument.

Returns
-------
raw : instance of Raw
    A Raw object containing FIF data.

Notes
-----
.. versionadded:: 0.9.0

When reading a FIF file, note that the first N seconds annotated
``BAD_ACQ_SKIP`` are **skipped**. They are removed from ``raw.times`` and
``raw.n_times`` parameters but ``raw.first_samp`` and ``raw.first_time``
are updated accordingly.

## mne.channels.make_standard_montage

```python
mne.channels.make_standard_montage(kind, head_size='auto')
```

Read a generic (built-in) standard montage that ships with MNE-Python.

Parameters
----------
kind : str
    The name of the montage to use.

    .. note::
        You can retrieve the names of all
        built-in montages via :func:`mne.channels.get_builtin_montages`.
head_size : float | None | str
    The head size (radius, in meters) to use for spherical montages.
    Can be None to not scale the read sizes. ``'auto'`` (default) will
    use 95mm for all montages except the ``'fsaverage*'``,
    ``'colin27*'``, ``'mgh*'``, and ``'artinis*'``, which are already in
    fsaverage's MRI coordinates (same as MNI).

Returns
-------
montage : instance of DigMontage
    The montage.

See Also
--------
get_builtin_montages
make_dig_montage
read_custom_montage

Notes
-----
Individualized (digitized) electrode positions should be read in using
:func:`read_dig_captrak`, :func:`read_dig_curry`,
:func:`read_dig_egi`, :func:`read_dig_fif`, :func:`read_dig_polhemus_isotrak`,
:func:`read_dig_hpts`, or manually made with :func:`make_dig_montage`.

.. versionadded:: 0.19.0
