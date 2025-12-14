import React, { useMemo } from 'react';
import ReactECharts from 'echarts-for-react';
import type { KlineData, Marker } from '../types';
import dayjs from 'dayjs';

interface KlineChartProps {
  data: KlineData[];
  markers: Marker[];
  onMarkerClick?: (marker: Marker) => void;
  onDateClick?: (date: string) => void;
}

const KlineChart: React.FC<KlineChartProps> = ({ data, markers, onMarkerClick, onDateClick }) => {
  const option = useMemo(() => {
    if (!data || data.length === 0) {
      return {};
    }

    const dates = data.map((d) => d.date);
    const klineData = data.map((d) => [
      parseFloat(d.open),
      parseFloat(d.close),
      parseFloat(d.low),
      parseFloat(d.high),
    ]);
    const volumes = data.map((d) => parseFloat(d.volume));

    // 生成标记点
    const buyMarkers = markers
      .filter((m) => m.type === 'buy')
      .map((m) => ({
        name: '买入',
        coord: [m.date, parseFloat(m.price || '0')],
        value: m.price,
        itemStyle: { color: '#52c41a' },
        marker: m,
      }));

    const sellMarkers = markers
      .filter((m) => m.type === 'sell')
      .map((m) => ({
        name: '卖出',
        coord: [m.date, parseFloat(m.price || '0')],
        value: m.price,
        itemStyle: { color: '#ff4d4f' },
        marker: m,
      }));

    const insightMarkers = markers
      .filter((m) => m.type === 'insight')
      .map((m) => {
        const dayData = data.find((d) => d.date === m.date);
        return {
          name: '感悟',
          coord: [m.date, dayData ? parseFloat(dayData.high) * 1.02 : 0],
          value: '感悟',
          itemStyle: { color: '#1890ff' },
          marker: m,
        };
      });

    return {
      tooltip: {
        trigger: 'axis',
        axisPointer: { type: 'cross' },
        formatter: (params: unknown[]) => {
          const param = params[0] as { axisValue: string; data: number[] };
          if (!param) return '';
          const date = param.axisValue;
          const kline = param.data;
          return `
            <div style="padding: 8px;">
              <div style="font-weight: bold; margin-bottom: 8px;">${date}</div>
              <div>开: ${kline[0]}</div>
              <div>高: ${kline[3]}</div>
              <div>低: ${kline[2]}</div>
              <div>收: ${kline[1]}</div>
            </div>
          `;
        },
      },
      legend: {
        data: ['K线', '成交量'],
        top: 10,
      },
      grid: [
        { left: '10%', right: '10%', top: 60, height: '50%' },
        { left: '10%', right: '10%', top: '70%', height: '16%' },
      ],
      xAxis: [
        {
          type: 'category',
          data: dates,
          gridIndex: 0,
          axisLine: { lineStyle: { color: '#8392A5' } },
          triggerEvent: true,
        },
        {
          type: 'category',
          data: dates,
          gridIndex: 1,
          axisLine: { lineStyle: { color: '#8392A5' } },
        },
      ],
      yAxis: [
        {
          scale: true,
          gridIndex: 0,
          splitLine: { show: true, lineStyle: { color: '#eee' } },
        },
        {
          scale: true,
          gridIndex: 1,
          splitLine: { show: false },
        },
      ],
      dataZoom: [
        {
          type: 'inside',
          xAxisIndex: [0, 1],
          start: 50,
          end: 100,
        },
        {
          show: true,
          xAxisIndex: [0, 1],
          type: 'slider',
          bottom: 10,
          start: 50,
          end: 100,
        },
      ],
      series: [
        {
          name: 'K线',
          type: 'candlestick',
          data: klineData,
          xAxisIndex: 0,
          yAxisIndex: 0,
          itemStyle: {
            color: '#ef232a',
            color0: '#14b143',
            borderColor: '#ef232a',
            borderColor0: '#14b143',
          },
          markPoint: {
            symbol: 'pin',
            symbolSize: 40,
            data: [
              ...buyMarkers.map((m) => ({
                ...m,
                symbol: 'arrow',
                symbolRotate: 0,
                symbolSize: [20, 30],
              })),
              ...sellMarkers.map((m) => ({
                ...m,
                symbol: 'arrow',
                symbolRotate: 180,
                symbolSize: [20, 30],
              })),
              ...insightMarkers.map((m) => ({
                ...m,
                symbol: 'diamond',
                symbolSize: 20,
              })),
            ],
          },
        },
        {
          name: '成交量',
          type: 'bar',
          data: volumes,
          xAxisIndex: 1,
          yAxisIndex: 1,
          itemStyle: {
            color: (params: { dataIndex: number }) => {
              const idx = params.dataIndex;
              if (idx === 0) return '#8392A5';
              return parseFloat(data[idx].close) >= parseFloat(data[idx - 1].close) ? '#ef232a' : '#14b143';
            },
          },
        },
      ],
    };
  }, [data, markers]);

  const onEvents = useMemo(
    () => ({
      click: (params: { componentType: string; data?: { marker?: Marker }; value?: string }) => {
        if (params.componentType === 'markPoint' && params.data?.marker) {
          onMarkerClick?.(params.data.marker);
        } else if (params.componentType === 'xAxis') {
          onDateClick?.(params.value || '');
        }
      },
    }),
    [onMarkerClick, onDateClick]
  );

  if (!data || data.length === 0) {
    return (
      <div style={{ height: 500, display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#999' }}>
        暂无K线数据
      </div>
    );
  }

  return (
    <ReactECharts
      option={option}
      style={{ height: 500, width: '100%' }}
      onEvents={onEvents}
      notMerge
    />
  );
};

export default KlineChart;
