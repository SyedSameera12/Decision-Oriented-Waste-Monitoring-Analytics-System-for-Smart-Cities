import { useEffect, useRef, useState } from 'react';
import toast from 'react-hot-toast';
import jsPDF from 'jspdf';
import 'jspdf-autotable';
import useAppStore from '../store/appStore';

export default function CityWasteMap() {
  const mapRef = useRef(null);
  const { alerts, sensors, assets, dropAsset, acknowledgeAllAlerts } = useAppStore();
  const [selectedAsset, setSelectedAsset] = useState(null);
  const [baseMap, setBaseMap] = useState('vector');
  const [tooltipInfo, setTooltipInfo] = useState({ display: 'none', top: 0, left: 0, data: null });
  const [cursorCoords, setCursorCoords] = useState(null);
  const [, setMapReady] = useState(false);
  const olMapRef = useRef(null);
  const vectorSourceRef = useRef(null);
  const baseLayerRef = useRef(null);
  const [filterType, setFilterType] = useState('all');

  const bins = assets.filter(a => a.type === 'bin');
  const trucks = assets.filter(a => a.type === 'truck');
  const filteredAssets = filterType === 'all' ? assets : assets.filter(a => a.type === filterType);

  useEffect(() => {
    if (!olMapRef.current || !selectedAsset) return;
    const asset = assets.find(a => a.id === selectedAsset);
    if (asset) {
      import('ol/proj').then(({ fromLonLat }) => {
        olMapRef.current.getView().animate({
          center: fromLonLat([asset.lon, asset.lat]),
          duration: 1000,
          zoom: Math.max(olMapRef.current.getView().getZoom(), 16)
        });
      });
    }
  }, [selectedAsset]);

  const getFillColor = (fill) => {
    if (fill >= 85) return '#ef4444';
    if (fill >= 60) return '#f97316';
    if (fill >= 35) return '#f59e0b';
    return '#22c55e';
  };

  const getFillTag = (fill) => {
    if (fill >= 85) return 'critical';
    if (fill >= 60) return 'high';
    if (fill >= 35) return 'medium';
    return 'low';
  };

  useEffect(() => {
    if (!mapRef.current) return;
    let map;
    const initMap = async () => {
      try {
        const ol = await import('ol');
        const TileLayer = (await import('ol/layer/Tile')).default;
        const VectorLayer = (await import('ol/layer/Vector')).default;
        const VectorSource = (await import('ol/source/Vector')).default;
        const OSM = (await import('ol/source/OSM')).default;
        const View = (await import('ol/View')).default;
        const { fromLonLat, toLonLat } = await import('ol/proj');
        const Feature = (await import('ol/Feature')).default;
        const Point = (await import('ol/geom/Point')).default;
        const { Style, Circle, Fill, Stroke, Text, RegularShape } = await import('ol/style');
        const { getVectorContext } = await import('ol/render');

        const vectorSource = new VectorSource();
        vectorSourceRef.current = vectorSource;

        const vectorLayer = new VectorLayer({
          source: vectorSource,
          style: function (feature) {
            const data = feature.get('data');
            const isSelected = feature.get('selected');
            const isTruck = data.type === 'truck';
            const color = isTruck ? '#3b82f6' : getFillColor(data.fill);

            if (isTruck) {
              return new Style({
                image: new RegularShape({
                  points: 3,
                  radius: isSelected ? 12 : 9,
                  fill: new Fill({ color }),
                  stroke: new Stroke({ color: '#fff', width: isSelected ? 3 : 1.5 }),
                  rotation: 0,
                }),
                text: new Text({
                  text: isSelected ? data.label : '',
                  offsetY: -18,
                  fill: new Fill({ color: '#fff' }),
                  backgroundFill: new Fill({ color: 'rgba(0,0,0,0.7)' }),
                  padding: [2, 4, 2, 4],
                  font: '11px "JetBrains Mono"',
                }),
              });
            }

            return new Style({
              image: new Circle({
                radius: isSelected ? 9 : 7,
                fill: new Fill({ color }),
                stroke: new Stroke({ color: '#fff', width: isSelected ? 3 : 1.5 }),
              }),
              text: new Text({
                text: isSelected ? `${data.label} (${data.fill}%)` : '',
                offsetY: -16,
                fill: new Fill({ color: '#fff' }),
                backgroundFill: new Fill({ color: 'rgba(0,0,0,0.7)' }),
                padding: [2, 4, 2, 4],
                font: '11px "JetBrains Mono"',
              }),
            });
          },
        });

        const baseLayer = new TileLayer({ source: new OSM(), className: 'ol-layer-dark' });
        baseLayerRef.current = baseLayer;

        map = new ol.Map({
          target: mapRef.current,
          layers: [baseLayer, vectorLayer],
          view: new View({ center: fromLonLat([78.4100, 17.4350]), zoom: 14 }),
        });

        let start = Date.now();
        vectorLayer.on('postrender', (event) => {
          const frameState = event.frameState;
          const elapsed = frameState.time - start;
          const mapContext = getVectorContext(event);
          let duration = 2000;
          let progress = (elapsed % duration) / duration;
          let radius = 7 + progress * 25;
          let opacity = 1 - progress;

          vectorSource.getFeatures().forEach(feature => {
            const data = feature.get('data');
            if (data.type === 'bin' && data.fill >= 75) {
              const colorBase = getFillColor(data.fill);
              const hexAlpha = Math.max(0, Math.floor(opacity * 255)).toString(16).padStart(2, '0');
              const pulseStyle = new Style({
                image: new Circle({ radius, stroke: new Stroke({ color: colorBase + hexAlpha, width: 2 }) })
              });
              mapContext.setStyle(pulseStyle);
              mapContext.drawGeometry(feature.getGeometry());
            }
          });
          map.render();
        });

        map.on('singleclick', function (evt) {
          const feature = map.forEachFeatureAtPixel(evt.pixel, function (feat) { return feat; });
          if (feature) {
            setSelectedAsset(feature.get('data').id);
          } else {
            setSelectedAsset(null);
            const coords = toLonLat(evt.coordinate);
            const coordStr = `${coords[1].toFixed(5)}, ${coords[0].toFixed(5)}`;
            navigator.clipboard.writeText(coordStr);
            toast.success(`Copied: ${coordStr}`);
          }
        });

        map.on('pointermove', function (evt) {
          if (evt.dragging) { setTooltipInfo(prev => ({ ...prev, display: 'none' })); return; }
          const coords = toLonLat(evt.coordinate);
          setCursorCoords(coords);
          const feature = map.forEachFeatureAtPixel(evt.pixel, function (feat) { return feat; });
          if (feature) {
            setTooltipInfo({ display: 'block', left: evt.pixel[0] + 15, top: evt.pixel[1] + 15, data: feature.get('data') });
            map.getTargetElement().style.cursor = 'pointer';
          } else {
            setTooltipInfo(prev => ({ ...prev, display: 'none' }));
            map.getTargetElement().style.cursor = 'crosshair';
          }
        });

        assets.forEach(a => {
          const feature = new Feature({ geometry: new Point(fromLonLat([a.lon, a.lat])), data: a, selected: false });
          feature.setId(a.id);
          vectorSource.addFeature(feature);
        });

        olMapRef.current = map;
        setMapReady(true);
      } catch (e) { console.warn('OpenLayers init:', e); }
    };
    initMap();
    return () => { if (map) map.setTarget(null); };
  }, [assets]);

  useEffect(() => {
    if (!baseLayerRef.current) return;
    const updateBasemap = async () => {
      if (baseMap === 'satellite') {
        const XYZ = (await import('ol/source/XYZ')).default;
        baseLayerRef.current.setSource(new XYZ({ url: 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}' }));
        baseLayerRef.current.setClassName('');
      } else {
        const OSM = (await import('ol/source/OSM')).default;
        baseLayerRef.current.setSource(new OSM());
        baseLayerRef.current.setClassName('ol-layer-dark');
      }
    };
    updateBasemap();
  }, [baseMap]);

  useEffect(() => {
    if (!vectorSourceRef.current) return;
    const source = vectorSourceRef.current;
    const currentIds = new Set(assets.map(a => a.id));
    source.getFeatures().forEach(f => {
      const id = f.getId();
      if (!currentIds.has(id)) source.removeFeature(f);
      else f.set('selected', id === selectedAsset);
    });
    if (selectedAsset && !currentIds.has(selectedAsset)) setSelectedAsset(null);
  }, [selectedAsset, assets]);

  const generateBinReportPDF = (assetId) => {
    const asset = assets.find(a => a.id === assetId);
    if (!asset) return;
    try {
      const doc = new jsPDF();
      doc.setFontSize(20);
      doc.setTextColor(16, 185, 129);
      doc.text("BIN STATUS REPORT", 105, 20, { align: 'center' });
      doc.setFontSize(12);
      doc.setTextColor(30, 40, 50);
      doc.text(`Bin ID: ${asset.id}`, 20, 40);
      doc.text(`Location: ${asset.label}`, 20, 50);
      doc.text(`Zone: ${asset.zone}`, 20, 60);
      doc.text(`Fill Level: ${asset.fill}%`, 20, 70);
      doc.text(`Risk Score: ${asset.risk}/100`, 20, 80);
      doc.text(`Category: ${asset.category}`, 20, 90);
      doc.autoTable({
        startY: 100,
        head: [['Time', 'Fill %', 'Temp °C', 'Odor Index', 'Status']],
        body: [
          ['Now', `${asset.fill}%`, '32', asset.fill > 70 ? 'High' : 'Normal', 'Active'],
          ['-1 hr', `${Math.max(0, asset.fill - 8)}%`, '31', 'Normal', 'Active'],
          ['-3 hr', `${Math.max(0, asset.fill - 22)}%`, '30', 'Normal', 'Active'],
          ['-6 hr', `${Math.max(0, asset.fill - 40)}%`, '28', 'Low', 'Active'],
        ],
        theme: 'grid',
        headStyles: { fillColor: [16, 185, 129] },
      });
      doc.save(`SENTINEL_BinReport_${asset.id}.pdf`);
      toast.success(`Report downloaded for ${asset.id}`);
    } catch (e) { console.error(e); toast.error('Failed to generate PDF'); }
  };

  return (
    <div style={{ display: 'flex', gap: '16px', height: 'calc(100vh - 96px)' }}>
      <div style={{ flex: 1, position: 'relative' }}>
        <div ref={mapRef} className="map-container" style={{ height: '100%', cursor: 'crosshair' }}>
          <style>{`.ol-layer-dark { filter: brightness(0.6) contrast(1.2) saturate(0.3) hue-rotate(90deg); }`}</style>
        </div>

        <div className="map-overlay top-left">
          <div style={{ display: 'flex', gap: '8px' }}>
            {[
              { label: 'Total Bins', value: bins.length, color: 'accent' },
              { label: 'Overflow Risk', value: bins.filter(b => b.fill >= 80).length, color: 'danger' },
              { label: 'Trucks Active', value: trucks.filter(t => t.status !== 'idle').length, color: 'success' },
            ].map((s, i) => (
              <div key={i} style={{
                background: 'rgba(11, 17, 32, 0.9)', backdropFilter: 'blur(20px)',
                border: '1px solid var(--border-primary)', borderRadius: 'var(--radius-md)',
                padding: '10px 16px', minWidth: '110px',
              }}>
                <div style={{ fontSize: '10px', color: 'var(--text-tertiary)', textTransform: 'uppercase', letterSpacing: '1px', fontWeight: 600 }}>{s.label}</div>
                <div style={{ fontSize: '24px', fontWeight: 800, fontFamily: 'var(--font-mono)', color: `var(--${s.color === 'accent' ? 'accent-primary' : s.color === 'danger' ? 'accent-danger' : 'accent-success'})`, marginTop: '2px' }}>{s.value}</div>
              </div>
            ))}
          </div>
        </div>

        <div className="map-overlay bottom-left" style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
          <div style={{ display: 'flex', gap: '4px' }}>
            <button className={`btn btn-sm ${baseMap === 'vector' ? 'btn-primary' : 'btn-secondary'}`} onClick={() => setBaseMap('vector')}>Street Map</button>
            <button className={`btn btn-sm ${baseMap === 'satellite' ? 'btn-primary' : 'btn-secondary'}`} onClick={() => setBaseMap('satellite')}>Satellite</button>
          </div>
          <div style={{
            background: 'rgba(11, 17, 32, 0.9)', backdropFilter: 'blur(20px)',
            border: '1px solid var(--border-primary)', borderRadius: 'var(--radius-md)',
            padding: '8px 14px', fontSize: '11px', fontFamily: 'var(--font-mono)', color: 'var(--accent-primary)',
          }}>
            {cursorCoords ? `LAT: ${cursorCoords[1].toFixed(5)}  LON: ${cursorCoords[0].toFixed(5)}` : 'Hyderabad, Telangana'} | WGS84
          </div>
        </div>

        {tooltipInfo.display === 'block' && tooltipInfo.data && (
          <div style={{
            position: 'absolute', top: tooltipInfo.top, left: tooltipInfo.left,
            background: 'rgba(11, 17, 32, 0.95)', backdropFilter: 'blur(10px)',
            border: `1px solid ${tooltipInfo.data.type === 'truck' ? '#3b82f6' : getFillColor(tooltipInfo.data.fill)}`, borderRadius: '6px',
            padding: '8px 12px', zIndex: 100, pointerEvents: 'none',
            boxShadow: '0 4px 12px rgba(0,0,0,0.5)', minWidth: '140px'
          }}>
            <div style={{ fontSize: '10px', color: 'var(--text-tertiary)', textTransform: 'uppercase', marginBottom: '2px' }}>
              {tooltipInfo.data.type === 'truck' ? '🚛 Collection Truck' : `🗑️ ${tooltipInfo.data.category} bin`}
            </div>
            <div style={{ fontSize: '13px', fontWeight: 700, color: 'white', display: 'flex', justifyContent: 'space-between' }}>
              {tooltipInfo.data.id}
              <span style={{ color: tooltipInfo.data.type === 'truck' ? '#3b82f6' : getFillColor(tooltipInfo.data.fill), marginLeft: '8px' }}>{tooltipInfo.data.fill}%</span>
            </div>
            <div style={{ fontSize: '11px', color: 'var(--text-secondary)', marginTop: '4px', fontFamily: 'var(--font-mono)' }}>
              {tooltipInfo.data.type === 'truck' ? `${tooltipInfo.data.speed} km/h • ${tooltipInfo.data.heading}` : `${tooltipInfo.data.zone} • ${tooltipInfo.data.label}`}
            </div>
          </div>
        )}
      </div>

      {/* Right Panel — Asset List */}
      <div style={{ width: '340px', display: 'flex', flexDirection: 'column', gap: '12px', overflow: 'hidden' }}>
        {alerts.filter(a => !a.acknowledged).length > 0 && (
          <div className="card alert-pulse" style={{ borderColor: 'rgba(239, 68, 68, 0.4)', padding: '12px 16px', cursor: 'pointer' }} onClick={() => {
            acknowledgeAllAlerts();
            toast('Alerts acknowledged.', { icon: '✅' });
          }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px' }}>
              <span style={{ fontSize: '16px' }}>⚠️</span>
              <span style={{ fontWeight: 700, fontSize: '13px', color: 'var(--accent-danger)' }}>
                {alerts.filter(a => !a.acknowledged).length} Active Alerts
              </span>
            </div>
            {alerts.filter(a => !a.acknowledged).slice(0, 2).map(a => (
              <div key={a.id} style={{ fontSize: '11px', color: 'var(--text-secondary)', padding: '3px 0' }}>• {a.message}</div>
            ))}
          </div>
        )}

        <div style={{ display: 'flex', gap: '4px' }}>
          {['all', 'bin', 'truck'].map(t => (
            <button key={t} className={`btn btn-sm ${filterType === t ? 'btn-primary' : 'btn-secondary'}`} onClick={() => setFilterType(t)}>
              {t === 'all' ? '📍 All' : t === 'bin' ? '🗑️ Bins' : '🚛 Trucks'}
            </button>
          ))}
        </div>

        <div className="card" style={{ flex: 1, overflow: 'hidden', display: 'flex', flexDirection: 'column', padding: '0' }}>
          <div style={{ padding: '14px 16px', borderBottom: '1px solid var(--border-primary)', display: 'flex', justifyContent: 'space-between' }}>
            <div className="card-title">
              <span className="icon">📡</span> Assets ({filteredAssets.length})
            </div>
            <button className="btn btn-sm btn-secondary" onClick={() => toast.success('Map data refreshed.')}>Refresh</button>
          </div>
          <div style={{ flex: 1, overflow: 'auto' }}>
            {filteredAssets.sort((a, b) => b.fill - a.fill).map((asset) => (
              <div
                key={asset.id}
                onClick={() => setSelectedAsset(asset.id === selectedAsset ? null : asset.id)}
                style={{
                  padding: '12px 16px',
                  borderBottom: '1px solid var(--border-primary)',
                  cursor: 'pointer',
                  background: selectedAsset === asset.id ? 'rgba(16, 185, 129, 0.05)' : 'transparent',
                  borderLeft: `3px solid ${asset.type === 'truck' ? '#3b82f6' : getFillColor(asset.fill)}`,
                  transition: 'all var(--transition-fast)',
                }}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '6px' }}>
                  <span style={{ fontWeight: 700, fontSize: '12px', fontFamily: 'var(--font-mono)', color: 'var(--text-primary)' }}>
                    {asset.type === 'truck' ? '🚛' : '🗑️'} {asset.id}
                  </span>
                  <span className={`tag tag-${asset.type === 'truck' ? 'info' : getFillTag(asset.fill)}`} style={{ fontSize: '10px' }}>
                    {asset.fill}%
                  </span>
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '11px', color: 'var(--text-secondary)' }}>
                  <span>{asset.label}</span>
                  <span style={{ fontFamily: 'var(--font-mono)' }}>{asset.type === 'truck' ? `${asset.speed} km/h` : asset.zone}</span>
                </div>
                <div className="threat-bar" style={{ marginTop: '6px' }}>
                  <div className={`threat-bar-fill ${asset.type === 'truck' ? 'low' : getFillTag(asset.fill)}`} style={{ width: `${asset.fill}%` }} />
                </div>

                {selectedAsset === asset.id && (
                  <div style={{ marginTop: '10px', padding: '10px', background: 'var(--bg-primary)', borderRadius: 'var(--radius-sm)', fontSize: '11px' }} onClick={e => e.stopPropagation()}>
                    <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '6px' }}>
                      <div><span style={{ color: 'var(--text-tertiary)' }}>{asset.type === 'bin' ? 'Category:' : 'Capacity:'}</span> {asset.type === 'bin' ? asset.category : asset.capacity}</div>
                      <div><span style={{ color: 'var(--text-tertiary)' }}>Status:</span> <span style={{ color: asset.status === 'active' || asset.status === 'en_route' ? 'var(--accent-success)' : 'var(--accent-warning)' }}>{asset.status}</span></div>
                      <div><span style={{ color: 'var(--text-tertiary)' }}>Lat:</span> <span style={{ fontFamily: 'var(--font-mono)' }}>{asset.lat.toFixed(4)}</span></div>
                      <div><span style={{ color: 'var(--text-tertiary)' }}>Lon:</span> <span style={{ fontFamily: 'var(--font-mono)' }}>{asset.lon.toFixed(4)}</span></div>
                    </div>
                    <div style={{ display: 'flex', gap: '6px', marginTop: '12px' }}>
                      <button className="btn btn-sm btn-primary" onClick={() => generateBinReportPDF(asset.id)}>Report (PDF)</button>
                      {asset.type === 'bin' && (
                        <button className="btn btn-sm btn-secondary" onClick={() => toast.success(`Dispatch triggered for ${asset.id}`)}>Dispatch Truck</button>
                      )}
                      <button className="btn btn-sm btn-danger" onClick={() => {
                        dropAsset(asset.id);
                        toast.success(`Removed: ${asset.id}`);
                      }}>Remove</button>
                    </div>
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
