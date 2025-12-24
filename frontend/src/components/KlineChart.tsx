import React, { useMemo } from 'react';
import ReactECharts from 'echarts-for-react';
import type { KlineData, Marker } from '../types';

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
      parseFloat(d.open),   // 开盘价
      parseFloat(d.close),  // 收盘价
      parseFloat(d.low),    // 最低价
      parseFloat(d.high),   // 最高价
    ]);
    const volumes = data.map((d) => parseFloat(d.volume));

    // 调试日志
    if (data.length > 0) {
      console.log('K线数据样例 (最后3条):');
      console.log('原始数据:', data.slice(-3));
      console.log('ECharts数据格式 [开,收,低,高]:', klineData.slice(-3));
    }

    // 计算价格范围，用于标记点偏移
    const allPrices = klineData.flat();
    const minPrice = Math.min(...allPrices);
    const maxPrice = Math.max(...allPrices);
    const priceRange = maxPrice - minPrice;
    const offset = priceRange * 0.08; // 偏移8%

    // 生成标记点和连接线
    const buyMarkers = markers
      .filter((m) => m.type === 'buy')
      .map((m) => {
        const price = parseFloat(m.price || '0');
        return {
          name: '买入',
          coord: [m.date, price - offset], // 圆点在价格下方
          value: m.price,
          itemStyle: { color: '#52c41a' },
          marker: m,
          actualPrice: price,
        };
      });

    const sellMarkers = markers
      .filter((m) => m.type === 'sell')
      .map((m) => {
        const price = parseFloat(m.price || '0');
        return {
          name: '卖出',
          coord: [m.date, price + offset], // 圆点在价格上方
          value: m.price,
          itemStyle: { color: '#ff4d4f' },
          marker: m,
          actualPrice: price,
        };
      });

    const insightMarkers = markers
      .filter((m) => m.type === 'insight')
      .map((m) => {
        const dayData = data.find((d) => d.date === m.date);
        const highPrice = dayData ? parseFloat(dayData.high) : 0;
        return {
          name: '感悟',
          coord: [m.date, highPrice + offset], // 圆点在最高价上方
          value: '感悟',
          itemStyle: { color: '#1890ff' },
          marker: m,
          actualPrice: highPrice,
        };
      });

    // 生成连接线数据
    const markerLines = [
      ...buyMarkers.map((m) => ([
        { coord: [m.coord[0], m.actualPrice] },
        { coord: [m.coord[0], m.coord[1]], lineStyle: { color: '#52c41a', type: 'dashed', width: 1, opacity: 0.6 } },
      ])),
      ...sellMarkers.map((m) => ([
        { coord: [m.coord[0], m.actualPrice] },
        { coord: [m.coord[0], m.coord[1]], lineStyle: { color: '#ff4d4f', type: 'dashed', width: 1, opacity: 0.6 } },
      ])),
      ...insightMarkers.map((m) => ([
        { coord: [m.coord[0], m.actualPrice] },
        { coord: [m.coord[0], m.coord[1]], lineStyle: { color: '#1890ff', type: 'dashed', width: 1, opacity: 0.6 } },
      ])),
    ];

    return {
      tooltip: {
        trigger: 'axis',
        axisPointer: { type: 'cross' },
        formatter: (params: unknown[]) => {
          console.log('=== Tooltip调试信息 ===');
          console.log('原始params:', params);

          const param = params[0] as { axisValue: string; data: number[] };
          if (!param) return '';

          const date = param.axisValue;
          let kline = param.data;

          console.log(`日期: ${date}`);
          console.log(`ECharts数据数组: ${JSON.stringify(kline)}`);
          console.log(`数组长度: ${kline.length}`);

          // 忽略第一个值，从第二个值开始使用
          if (kline.length >= 5) {
            console.log(`⚠️ 忽略第一个值 ${kline[0]}，使用后4个值`);
            kline = kline.slice(1); // 忽略第一个值
            console.log(`实际使用的数据: ${JSON.stringify(kline)}`);
          }

          console.log(`索引对应关系:`);
          console.log(`  kline[0] = ${kline[0]} (开盘价)`);
          console.log(`  kline[1] = ${kline[1]} (收盘价)`);
          console.log(`  kline[2] = ${kline[2]} (最低价)`);
          console.log(`  kline[3] = ${kline[3]} (最高价)`);

          console.log('====================');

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
            symbol: 'circle',
            symbolSize: 12,
            data: [
              ...buyMarkers.map((m) => ({
                ...m,
                symbol: 'circle',
                symbolSize: 12,
              })),
              ...sellMarkers.map((m) => ({
                ...m,
                symbol: 'circle',
                symbolSize: 12,
              })),
              ...insightMarkers.map((m) => ({
                ...m,
                symbol: 'circle',
                symbolSize: 12,
              })),
            ],
          },
          markLine: {
            symbol: 'none',
            silent: true,
            data: markerLines,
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
