import React, { useEffect, useState } from 'react';
import { Layout, Menu, Card, List, Button, Space, Popconfirm, message, Spin, Tag } from 'antd';
import { PlusOutlined, DeleteOutlined, ReloadOutlined, LineChartOutlined } from '@ant-design/icons';
import { useStockStore } from '../stores/stockStore';
import { stockApi } from '../services/api';
import type { KlineData, Marker, Stock } from '../types';
import KlineChart from '../components/KlineChart';
import MarkerForm from '../components/MarkerForm';
import StockSearch from '../components/StockSearch';
import ReactMarkdown from 'react-markdown';

const { Sider, Content } = Layout;

const StockPage: React.FC = () => {
  const { stocks, currentStock, markers, fetchStocks, setCurrentStock, addStock, deleteStock, fetchMarkers, addMarker, updateMarker, deleteMarker } = useStockStore();

  const [loading, setLoading] = useState(false);
  const [klineData, setKlineData] = useState<KlineData[]>([]);
  const [showStockSearch, setShowStockSearch] = useState(false);
  const [showMarkerForm, setShowMarkerForm] = useState(false);
  const [editingMarker, setEditingMarker] = useState<Marker | null>(null);
  const [selectedDate, setSelectedDate] = useState<string>('');

  useEffect(() => {
    fetchStocks();
  }, [fetchStocks]);

  useEffect(() => {
    if (currentStock) {
      loadStockData(currentStock);
    }
  }, [currentStock]);

  const loadStockData = async (stock: Stock) => {
    setLoading(true);
    try {
      const [klineRes] = await Promise.all([
        stockApi.getKline(stock.id),
        fetchMarkers(stock.id),
      ]);
      setKlineData(klineRes.data);
    } catch (error) {
      message.error('加载数据失败');
    } finally {
      setLoading(false);
    }
  };

  const handleMarkerClick = (marker: Marker) => {
    setEditingMarker(marker);
    setShowMarkerForm(true);
  };

  const handleDateClick = (date: string) => {
    setSelectedDate(date);
    setEditingMarker(null);
    setShowMarkerForm(true);
  };

  const handleMarkerSubmit = async (data: Partial<Marker>) => {
    if (editingMarker) {
      await updateMarker(editingMarker.id, data);
    } else {
      await addMarker(data as Parameters<typeof addMarker>[0]);
    }
    if (currentStock) {
      fetchMarkers(currentStock.id);
    }
  };

  const stockMarkers = markers.filter((m) => m.stock_id === currentStock?.id);

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Sider width={280} style={{ background: '#fff', padding: '16px 0' }}>
        <div style={{ padding: '0 16px', marginBottom: 16 }}>
          <Button type="primary" icon={<PlusOutlined />} block onClick={() => setShowStockSearch(true)}>
            添加股票
          </Button>
        </div>
        <Menu
          mode="inline"
          selectedKeys={currentStock ? [String(currentStock.id)] : []}
          items={stocks.map((stock) => ({
            key: String(stock.id),
            icon: <LineChartOutlined />,
            label: (
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <span>
                  {stock.name}
                  <Tag color={stock.market === 'A' ? 'red' : 'orange'} style={{ marginLeft: 8 }}>
                    {stock.market === 'A' ? 'A股' : '港股'}
                  </Tag>
                </span>
                <Popconfirm
                  title="确定删除此股票？"
                  onConfirm={(e) => {
                    e?.stopPropagation();
                    deleteStock(stock.id);
                  }}
                >
                  <DeleteOutlined
                    onClick={(e) => e.stopPropagation()}
                    style={{ color: '#999' }}
                  />
                </Popconfirm>
              </div>
            ),
          }))}
          onClick={({ key }) => {
            const stock = stocks.find((s) => String(s.id) === key);
            if (stock) setCurrentStock(stock);
          }}
        />
      </Sider>

      <Content style={{ padding: 24, background: '#f0f2f5' }}>
        {currentStock ? (
          <Spin spinning={loading}>
            <Card
              title={
                <Space>
                  <span>{currentStock.name}</span>
                  <Tag>{currentStock.code}</Tag>
                  <Tag color={currentStock.market === 'A' ? 'red' : 'orange'}>
                    {currentStock.market === 'A' ? 'A股' : '港股'}
                  </Tag>
                </Space>
              }
              extra={
                <Space>
                  <Button icon={<ReloadOutlined />} onClick={() => loadStockData(currentStock)}>
                    刷新
                  </Button>
                  <Button type="primary" icon={<PlusOutlined />} onClick={() => {
                    setEditingMarker(null);
                    setSelectedDate('');
                    setShowMarkerForm(true);
                  }}>
                    添加标记
                  </Button>
                </Space>
              }
            >
              <KlineChart
                data={klineData}
                markers={stockMarkers}
                onMarkerClick={handleMarkerClick}
                onDateClick={handleDateClick}
              />
            </Card>

            <Card title="标记列表" style={{ marginTop: 16 }}>
              <List
                dataSource={stockMarkers}
                renderItem={(item) => (
                  <List.Item
                    actions={[
                      <a key="edit" onClick={() => handleMarkerClick(item)}>编辑</a>,
                      <Popconfirm
                        key="delete"
                        title="确定删除?"
                        onConfirm={() => deleteMarker(item.id)}
                      >
                        <a style={{ color: '#ff4d4f' }}>删除</a>
                      </Popconfirm>,
                    ]}
                  >
                    <List.Item.Meta
                      title={
                        <Space>
                          <Tag color={item.type === 'buy' ? 'green' : item.type === 'sell' ? 'red' : 'blue'}>
                            {item.type === 'buy' ? '买入' : item.type === 'sell' ? '卖出' : '感悟'}
                          </Tag>
                          <span>{item.date}</span>
                          {item.price && <span>价格: {item.price}</span>}
                          {item.trade_type && (
                            <Tag>{item.trade_type === 'long' ? '长期' : '波动'}</Tag>
                          )}
                        </Space>
                      }
                      description={
                        item.reason ? (
                          <div style={{
                            backgroundColor: '#fafafa',
                            padding: '12px',
                            borderRadius: '4px',
                            border: '1px solid #f0f0f0'
                          }}>
                            <ReactMarkdown>{item.reason}</ReactMarkdown>
                          </div>
                        ) : null
                      }
                    />
                  </List.Item>
                )}
              />
            </Card>
          </Spin>
        ) : (
          <Card>
            <div style={{ textAlign: 'center', padding: '100px 0', color: '#999' }}>
              请从左侧选择一只股票查看K线图
            </div>
          </Card>
        )}
      </Content>

      <StockSearch
        visible={showStockSearch}
        onCancel={() => setShowStockSearch(false)}
        onAdd={addStock}
      />

      {currentStock && (
        <MarkerForm
          visible={showMarkerForm}
          marker={editingMarker}
          stockId={currentStock.id}
          defaultDate={selectedDate}
          onCancel={() => {
            setShowMarkerForm(false);
            setEditingMarker(null);
            setSelectedDate('');
          }}
          onSubmit={handleMarkerSubmit}
        />
      )}
    </Layout>
  );
};

export default StockPage;
