import React, { useEffect, useState } from 'react';
import { Card, Timeline, Select, DatePicker, Button, Space, Tag, Empty, message } from 'antd';
import { DownloadOutlined, FilterOutlined } from '@ant-design/icons';
import { timelineApi } from '../services/api';
import { useStockStore } from '../stores/stockStore';
import type { TimelineItem, MarkerType } from '../types';
import dayjs from 'dayjs';
import ReactMarkdown from 'react-markdown';

const { RangePicker } = DatePicker;

const TimelinePage: React.FC = () => {
  const { stocks, fetchStocks } = useStockStore();
  const [items, setItems] = useState<TimelineItem[]>([]);
  const [filters, setFilters] = useState<{
    stock_id?: number;
    type?: MarkerType;
    dateRange?: [string, string];
  }>({});

  useEffect(() => {
    fetchStocks();
  }, [fetchStocks]);

  useEffect(() => {
    loadTimeline();
  }, [filters]);

  const loadTimeline = async () => {
    try {
      const params: Record<string, string | number | undefined> = {};
      if (filters.stock_id) params.stock_id = filters.stock_id;
      if (filters.type) params.type = filters.type;
      if (filters.dateRange) {
        params.start_date = filters.dateRange[0];
        params.end_date = filters.dateRange[1];
      }
      const res = await timelineApi.get(params);
      setItems(res.data);
    } catch (error) {
      message.error('加载时间线失败');
    }
  };

  const handleExport = async () => {
    try {
      const params: Record<string, string | number | undefined> = {};
      if (filters.stock_id) params.stock_id = filters.stock_id;
      if (filters.type) params.type = filters.type;
      if (filters.dateRange) {
        params.start_date = filters.dateRange[0];
        params.end_date = filters.dateRange[1];
      }
      const res = await timelineApi.export(params);
      const blob = new Blob([res.data], { type: 'text/markdown' });
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `timeline_${dayjs().format('YYYY-MM-DD')}.md`;
      a.click();
      window.URL.revokeObjectURL(url);
      message.success('导出成功');
    } catch (error) {
      message.error('导出失败');
    }
  };

  const getTypeColor = (type: MarkerType) => {
    switch (type) {
      case 'buy': return 'green';
      case 'sell': return 'red';
      case 'insight': return 'blue';
    }
  };

  const getTypeLabel = (type: MarkerType) => {
    switch (type) {
      case 'buy': return '买入';
      case 'sell': return '卖出';
      case 'insight': return '感悟';
    }
  };

  // 按日期分组
  const groupedItems = items.reduce((acc, item) => {
    if (!acc[item.date]) {
      acc[item.date] = [];
    }
    acc[item.date].push(item);
    return acc;
  }, {} as Record<string, TimelineItem[]>);

  return (
    <div style={{ padding: 24, background: '#f0f2f5', minHeight: '100vh' }}>
      <Card
        title="交易时间线"
        extra={
          <Button type="primary" icon={<DownloadOutlined />} onClick={handleExport}>
            导出Markdown
          </Button>
        }
      >
        <Space style={{ marginBottom: 24 }} wrap>
          <FilterOutlined />
          <Select
            style={{ width: 200 }}
            placeholder="选择股票"
            allowClear
            onChange={(v) => setFilters((f) => ({ ...f, stock_id: v }))}
          >
            {stocks.map((s) => (
              <Select.Option key={s.id} value={s.id}>
                {s.name} ({s.code})
              </Select.Option>
            ))}
          </Select>

          <Select
            style={{ width: 120 }}
            placeholder="类型"
            allowClear
            onChange={(v) => setFilters((f) => ({ ...f, type: v }))}
          >
            <Select.Option value="buy">买入</Select.Option>
            <Select.Option value="sell">卖出</Select.Option>
            <Select.Option value="insight">感悟</Select.Option>
          </Select>

          <RangePicker
            onChange={(_, dateStrings) =>
              setFilters((f) => ({
                ...f,
                dateRange: dateStrings[0] ? [dateStrings[0], dateStrings[1]] : undefined,
              }))
            }
          />
        </Space>

        {items.length === 0 ? (
          <Empty description="暂无记录" />
        ) : (
          <Timeline mode="left">
            {Object.entries(groupedItems)
              .sort(([a], [b]) => b.localeCompare(a))
              .map(([date, dayItems]) => (
                <Timeline.Item
                  key={date}
                  label={<span style={{ fontWeight: 'bold' }}>{date}</span>}
                >
                  {dayItems.map((item) => (
                    <Card
                      key={item.id}
                      size="small"
                      style={{ marginBottom: 8 }}
                      title={
                        <Space>
                          <Tag color={getTypeColor(item.type)}>{getTypeLabel(item.type)}</Tag>
                          <span>{item.stock_name}</span>
                          <Tag>{item.stock_code}</Tag>
                        </Space>
                      }
                    >
                      {item.price && <div>价格: {item.price}</div>}
                      {item.trade_type && (
                        <div>类型: {item.trade_type === 'long' ? '长期' : '波动'}</div>
                      )}
                      {item.stop_loss && <div>止损: {item.stop_loss}</div>}
                      {item.take_profit && <div>止盈: {item.take_profit}</div>}
                      {item.reason && (
                        <div style={{
                          marginTop: 8,
                          padding: '8px',
                          backgroundColor: '#fafafa',
                          borderRadius: '4px',
                          border: '1px solid #f0f0f0'
                        }}>
                          <ReactMarkdown>{item.reason}</ReactMarkdown>
                        </div>
                      )}
                    </Card>
                  ))}
                </Timeline.Item>
              ))}
          </Timeline>
        )}
      </Card>
    </div>
  );
};

export default TimelinePage;
